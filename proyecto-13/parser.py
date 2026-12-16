"""Conversión de líneas de un log web en registros."""

import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime
from ipaddress import ip_address
from pathlib import Path

FORMATO_FECHA = "%d/%b/%Y:%H:%M:%S %z"

# Se compila una sola vez porque se aplica a cada línea del archivo.
# re.VERBOSE ignora los espacios del patrón: los reales se escriben como "\ ".
# re.ASCII evita que \d acepte dígitos de otros alfabetos.
PATRON = re.compile(
    r"""
    (?P<ip>\S+)\ \S+\ \S+\                      # IP, identidad y usuario
    \[(?P<fecha>[^\]]+)\]\                      # [16/Dec/2026:14:03:21 -0300]
    "(?P<metodo>[A-Z]+)\ (?P<ruta>\S+)\ HTTP/[\d.]+"\   # "GET /ruta HTTP/1.1"
    (?P<estado>[1-5]\d{2})\ (?:\d+|-)           # estado y tamaño
    (?:\ "(?:[^"\\]|\\.)*"){0,2}                # referer y user-agent (combined)
    """,
    re.VERBOSE | re.ASCII,
)


@dataclass(frozen=True, slots=True)
class Registro:
    """Datos de una petición al servidor."""

    ip: str
    fecha: datetime
    metodo: str
    ruta: str
    estado: int


def parsear_linea(linea: str) -> Registro | None:
    """Convierte una línea en un registro, o devuelve None si está mal formada."""
    # fullmatch y no match: así también se rechaza lo que sobra al final.
    coincidencia = PATRON.fullmatch(linea.strip())
    if coincidencia is None:
        return None
    try:
        # La regex solo mira la forma. Estas funciones rechazan valores
        # imposibles, como la IP 999.1.1.1 o el 31 de febrero.
        ip = str(ip_address(coincidencia["ip"]))
        fecha = datetime.strptime(coincidencia["fecha"], FORMATO_FECHA)
    except ValueError:
        return None
    return Registro(
        ip=ip,
        fecha=fecha,
        metodo=coincidencia["metodo"],
        ruta=coincidencia["ruta"],
        estado=int(coincidencia["estado"]),
    )


def parsear_lineas(lineas: Iterable[str]) -> Iterator[Registro | None]:
    """Genera un resultado por línea: un registro, o None si está mal formada.

    Las líneas vacías se saltean. Las mal formadas se entregan como None para
    que quien consume el generador pueda contarlas.
    """
    for linea in lineas:
        if linea.strip():
            yield parsear_linea(linea)


def leer_log(ruta: Path) -> Iterator[Registro | None]:
    """Lee el archivo de a una línea, sin cargarlo entero en memoria."""
    # Los logs reciben bytes arbitrarios de los clientes: con "replace" uno
    # inválido no corta la lectura.
    with ruta.open(encoding="utf-8", errors="replace") as archivo:
        yield from parsear_lineas(archivo)
