"""Gráficos: cada función recibe una tabla de analisis.py y guarda un PNG."""

from pathlib import Path

import matplotlib

# Agg dibuja directo a archivo: el script corre igual sin pantalla (WSL, servidor).
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from src.analisis import PELICULA, SERIE

# Cada tipo conserva su color en todos los gráficos. Los pares elegidos se
# distinguen también con daltonismo.
COLORES = {PELICULA: "#257de0", SERIE: "#f47230"}
NOMBRES = {PELICULA: "Películas", SERIE: "Series"}
COLOR_RECIENTES = "#008a17"
COLOR_ANTIGUAS = "#6a4ce2"
TINTA = "#191919"
TINTA_SUAVE = "#666666"
GRILLA = "#e4e4e4"

ESTILO = {
    "text.color": TINTA,
    "axes.labelcolor": TINTA_SUAVE,
    "xtick.color": TINTA_SUAVE,
    "ytick.color": TINTA_SUAVE,
    "axes.edgecolor": GRILLA,
    "grid.color": GRILLA,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 14,
    "axes.axisbelow": True,
    "legend.frameon": False,
}


def _guardar(figura: Figure, ruta: Path) -> Path:
    """Guarda la figura y libera su memoria."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(ruta, dpi=150, bbox_inches="tight", facecolor="white")
    # pyplot mantiene abiertas las figuras hasta que se cierran a mano.
    plt.close(figura)
    return ruta


def _rotular(ejes: Axes, titulo: str, x: str, y: str) -> None:
    """Pone el título y los nombres de los ejes."""
    ejes.set_title(titulo)
    ejes.set_xlabel(x)
    ejes.set_ylabel(y)


def grafico_titulos_por_anio(tabla: pd.DataFrame, ruta: Path) -> Path:
    """Pregunta 1: columnas agrupadas por año."""
    figura, ejes = plt.subplots(figsize=(10, 5))
    ancho = 0.4
    for tipo, desplazamiento in ((PELICULA, -ancho / 2), (SERIE, ancho / 2)):
        ejes.bar(
            [anio + desplazamiento for anio in tabla.index],
            tabla[tipo],
            width=ancho,
            color=COLORES[tipo],
            edgecolor="white",
            label=NOMBRES[tipo],
        )
    ejes.set_xticks(list(tabla.index))
    ejes.grid(axis="y")
    _rotular(
        ejes,
        "Netflix sumó cada vez más títulos hasta 2019",
        "Año de incorporación al catálogo",
        "Títulos agregados",
    )
    ejes.legend()
    return _guardar(figura, ruta)


def grafico_paises(tabla: pd.DataFrame, ruta: Path) -> Path:
    """Pregunta 2: barras horizontales apiladas por tipo."""
    figura, ejes = plt.subplots(figsize=(10, 5.5))
    inicio = pd.Series(0, index=tabla.index)
    for tipo in (PELICULA, SERIE):
        ejes.barh(
            tabla.index,
            tabla[tipo],
            left=inicio,
            height=0.6,
            color=COLORES[tipo],
            edgecolor="white",
            label=NOMBRES[tipo],
        )
        inicio = inicio + tabla[tipo]
    for posicion, total in enumerate(inicio):
        ejes.annotate(
            f"{total}", (total, posicion), xytext=(5, 0),
            textcoords="offset points", va="center",
        )
    # barh dibuja de abajo hacia arriba; se invierte para que el primero quede arriba.
    ejes.invert_yaxis()
    ejes.grid(axis="x")
    _rotular(
        ejes,
        "Estados Unidos lidera con amplia ventaja",
        "Títulos en los que participó el país",
        "País",
    )
    ejes.legend(loc="lower right")
    return _guardar(figura, ruta)


def grafico_generos(tabla: pd.DataFrame, ruta: Path) -> Path:
    """Pregunta 3: un panel por tipo, con la misma escala."""
    # La escala compartida permite comparar el largo de las barras entre paneles.
    figura, paneles = plt.subplots(1, 2, figsize=(13, 5), sharex=True)
    for ejes, tipo in zip(paneles, (PELICULA, SERIE)):
        datos = tabla[tabla["type"] == tipo]
        barras = ejes.barh(
            datos["listed_in"],
            datos["porcentaje"],
            height=0.6,
            color=COLORES[tipo],
            label=NOMBRES[tipo],
        )
        ejes.bar_label(barras, fmt="%.0f%%", padding=4)
        ejes.invert_yaxis()
        ejes.grid(axis="x")
        _rotular(
            ejes,
            f"Géneros más comunes en {NOMBRES[tipo].lower()}",
            f"% de las {NOMBRES[tipo].lower()} (un título puede tener varios)",
            "Género",
        )
        ejes.legend(loc="lower right")
    figura.tight_layout(w_pad=3)
    return _guardar(figura, ruta)


def grafico_duracion(tabla: pd.DataFrame, ruta: Path) -> Path:
    """Pregunta 4: mediana por década con la franja del 50 % central."""
    figura, ejes = plt.subplots(figsize=(10, 5))
    decadas = [f"{decada}s" for decada in tabla.index]
    color = COLORES[PELICULA]
    # astype(float): matplotlib no sabe rellenar con los enteros nulables de pandas.
    ejes.fill_between(
        decadas, tabla["q1"].astype(float), tabla["q3"].astype(float),
        color=color, alpha=0.12, linewidth=0, label="50 % central de las películas",
    )
    ejes.plot(
        decadas, tabla["mediana"].astype(float),
        color=color, linewidth=2, marker="o", markersize=8, label="Mediana",
    )
    for decada, mediana in zip(decadas, tabla["mediana"]):
        ejes.annotate(
            f"{mediana:.0f}", (decada, mediana), xytext=(0, 10),
            textcoords="offset points", ha="center",
        )
    ejes.set_ylim(bottom=0)
    ejes.grid(axis="y")
    _rotular(
        ejes,
        "Las películas del catálogo son más cortas desde 2010",
        "Década de estreno",
        "Duración (minutos)",
    )
    ejes.legend(loc="lower left")
    return _guardar(figura, ruta)


def grafico_demora(tabla: pd.DataFrame, ruta: Path) -> Path:
    """Pregunta 5: peso de las películas recientes y antiguas por año."""
    figura, ejes = plt.subplots(figsize=(10, 5))
    for columna, color, nombre in (
        ("recientes", COLOR_RECIENTES, "Estrenadas ese año o el anterior"),
        ("antiguas", COLOR_ANTIGUAS, "Con 10 años o más"),
    ):
        ejes.plot(
            list(tabla.index), tabla[columna].astype(float),
            color=color, linewidth=2, marker="o", markersize=8, label=nombre,
        )
        # Solo los extremos: alcanzan para leer el cambio sin llenar de números.
        for anio in (tabla.index[0], tabla.index[-1]):
            valor = tabla.loc[anio, columna]
            ejes.annotate(
                f"{valor:.0f}%", (anio, valor), xytext=(0, 10),
                textcoords="offset points", ha="center",
            )
    ejes.set_xticks(list(tabla.index))
    ejes.set_ylim(0, 100)
    ejes.grid(axis="y")
    _rotular(
        ejes,
        "Netflix pasó de sumar casi solo estrenos a sumar también películas viejas",
        "Año de incorporación al catálogo",
        "% de las películas agregadas ese año",
    )
    ejes.legend(loc="upper right")
    return _guardar(figura, ruta)


def generar_todos(tablas: dict[str, pd.DataFrame], carpeta: Path) -> list[Path]:
    """Genera todos los gráficos; cada tabla se busca por el nombre de su archivo."""
    funciones = {
        "1_titulos_por_anio": grafico_titulos_por_anio,
        "2_paises": grafico_paises,
        "3_generos": grafico_generos,
        "4_duracion": grafico_duracion,
        "5_demora": grafico_demora,
    }
    # rc_context aplica el estilo solo acá, sin cambiar la configuración global.
    with plt.rc_context(ESTILO):
        return [
            funcion(tablas[nombre], carpeta / f"{nombre}.png")
            for nombre, funcion in funciones.items()
        ]
