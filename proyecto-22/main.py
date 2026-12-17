"""Punto de entrada del panel del clima."""

from __future__ import annotations

import argparse
import asyncio
import math
import sys
from collections.abc import Sequence
from pathlib import Path

import httpx
from rich.console import Console

from clima.cache import Cache
from clima.cliente import ClienteClima
from clima.modelos import Resultado
from clima.vista import mostrar

CARPETA_CACHE = Path(__file__).parent / "cache"
CIUDADES = ["Asunción", "Buenos Aires", "Montevideo", "Madrid", "Tokio"]


def _minutos(texto: str) -> float:
    """Valida el TTL: cero es válido y significa no usar la caché."""
    valor = float(texto)
    if not math.isfinite(valor) or valor < 0:
        raise argparse.ArgumentTypeError("debe ser un número mayor o igual a 0")
    return valor


def _ciudad(texto: str) -> str:
    """Rechaza nombres vacíos antes de gastar una petición."""
    if not texto.strip():
        raise argparse.ArgumentTypeError("el nombre no puede estar vacío")
    return texto.strip()


def leer_argumentos(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Interpreta la línea de comandos."""
    parser = argparse.ArgumentParser(description="Panel del clima (Open-Meteo)")
    parser.add_argument(
        "ciudades", nargs="*", type=_ciudad, help="ciudades a consultar"
    )
    parser.add_argument(
        "--ttl",
        type=_minutos,
        default=10,
        metavar="MIN",
        help="minutos que vale la caché (por defecto: 10)",
    )
    return parser.parse_args(argv)


async def consultar(ciudades: Sequence[str], ttl_minutos: float) -> list[Resultado]:
    """Abre un único cliente HTTP para reutilizar las conexiones."""
    cache = Cache(CARPETA_CACHE, ttl=ttl_minutos * 60)
    async with httpx.AsyncClient(timeout=5) as http:
        return await ClienteClima(http, cache).obtener_varias(ciudades)


def main(argv: Sequence[str] | None = None) -> int:
    """Devuelve 1 si ninguna ciudad tuvo datos para mostrar."""
    argumentos = leer_argumentos(argv)
    # Un dict quita repetidas conservando el orden; dos consultas iguales en
    # paralelo no llegarían a aprovechar la caché.
    ciudades = list(
        {c.casefold(): c for c in argumentos.ciudades or CIUDADES}.values()
    )
    resultados = asyncio.run(consultar(ciudades, argumentos.ttl))
    mostrar(resultados, Console())
    return 0 if any(r.clima for r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
