"""Presentación de los resultados en una tabla de rich."""

from __future__ import annotations

from collections.abc import Iterable
from datetime import date

from rich.console import Console
from rich.markup import escape
from rich.table import Table

from clima.modelos import Clima, Origen, Resultado

DIAS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")

# Códigos WMO que usa Open-Meteo.
ESTADOS = {
    0: "despejado",
    1: "casi despejado",
    2: "algo nublado",
    3: "nublado",
    45: "niebla",
    48: "niebla con escarcha",
    51: "llovizna leve",
    53: "llovizna",
    55: "llovizna intensa",
    56: "llovizna helada",
    57: "llovizna helada",
    61: "lluvia leve",
    63: "lluvia",
    65: "lluvia intensa",
    66: "lluvia helada",
    67: "lluvia helada",
    71: "nieve leve",
    73: "nieve",
    75: "nieve intensa",
    77: "granos de nieve",
    80: "chaparrones leves",
    81: "chaparrones",
    82: "chaparrones fuertes",
    85: "chaparrones de nieve",
    86: "chaparrones de nieve",
    95: "tormenta",
    96: "tormenta con granizo",
    99: "tormenta con granizo",
}

COLORES = {
    Origen.EN_VIVO: "green",
    Origen.CACHE: "cyan",
    Origen.RESPALDO: "yellow",
    Origen.ERROR: "red",
}


def describir_estado(codigo: int) -> str:
    """Traduce el código WMO a texto."""
    return ESTADOS.get(codigo, f"código {codigo}")


def describir_antiguedad(segundos: float) -> str:
    """Expresa una edad en la unidad más cómoda de leer."""
    if segundos < 60:
        return "hace menos de 1 min"
    minutos = int(segundos // 60)
    if minutos < 60:
        return f"hace {minutos} min"
    horas = minutos // 60
    if horas < 24:
        return f"hace {horas} h"
    dias = horas // 24
    return f"hace {dias} día" + ("" if dias == 1 else "s")


def _describir_pronostico(clima: Clima) -> str:
    """Una línea por día. Los nombres son propios para no depender del locale."""
    return "\n".join(
        f"{DIAS[date.fromisoformat(dia.fecha).weekday()]} "
        f"{dia.minima:.0f}/{dia.maxima:.0f} °C, {describir_estado(dia.codigo)}"
        for dia in clima.pronostico
    )


def _describir_origen(resultado: Resultado) -> str:
    texto = resultado.origen.value
    if resultado.origen in (Origen.CACHE, Origen.RESPALDO):
        texto += f"\n{describir_antiguedad(resultado.antiguedad)}"
    color = COLORES[resultado.origen]
    return f"[{color}]{texto}[/{color}]"


def crear_tabla(resultados: Iterable[Resultado]) -> Table:
    """Arma la tabla con una fila por ciudad."""
    tabla = Table(title="Panel del clima", show_lines=True)
    tabla.add_column("Ciudad")
    tabla.add_column("Temp.", justify="right", no_wrap=True)
    tabla.add_column("Viento", justify="right", no_wrap=True)
    tabla.add_column("Estado")
    tabla.add_column("Próximos días")
    tabla.add_column("Dato")
    for resultado in resultados:
        clima = resultado.clima
        if clima is None:
            # escape: un nombre con corchetes no debe leerse como estilo.
            celdas = (escape(resultado.consulta), "-", "-", "-", "-")
        else:
            nombre = escape(clima.ciudad.nombre)
            if clima.ciudad.pais:
                nombre += f"\n[dim]{escape(clima.ciudad.pais)}[/dim]"
            celdas = (
                nombre,
                f"{clima.temperatura:.1f} °C",
                f"{clima.viento:.0f} km/h",
                describir_estado(clima.codigo),
                _describir_pronostico(clima),
            )
        tabla.add_row(*celdas, _describir_origen(resultado))
    return tabla


def mostrar(resultados: list[Resultado], consola: Console) -> None:
    """Imprime la tabla y, debajo, el motivo de cada problema."""
    consola.print(crear_tabla(resultados))
    for resultado in resultados:
        if resultado.error:
            color = COLORES[resultado.origen]
            consola.print(
                f"[{color}]{escape(resultado.consulta)}:[/{color}] "
                f"{escape(resultado.error)}"
            )
