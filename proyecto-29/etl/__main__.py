"""Línea de comandos: python -m etl --modo hilos."""

import argparse
import logging
import sys
import time
from pathlib import Path

from etl import con_asyncio, con_hilos, secuencial
from etl.extraer import Config
from etl.registro import configurar_logging

RUTA_DB = Path(__file__).parent.parent / "data" / "etl.db"
MODOS = {
    "secuencial": secuencial.ejecutar,
    "hilos": con_hilos.ejecutar,
    "asyncio": con_asyncio.ejecutar,
}


def entero_positivo(texto: str) -> int:
    """Valida un argumento entero mayor que cero."""
    numero = int(texto)
    if numero < 1:
        raise argparse.ArgumentTypeError("debe ser mayor que cero")
    return numero


def main(argv: list[str] | None = None) -> int:
    """Corre el pipeline. Devuelve 1 si hubo algún fallo."""
    base = Config()
    parser = argparse.ArgumentParser(prog="python -m etl", description=__doc__)
    parser.add_argument("--modo", choices=MODOS, default="asyncio")
    parser.add_argument("--paginas", type=entero_positivo, default=base.paginas)
    parser.add_argument(
        "--concurrencia", type=entero_positivo, default=base.concurrencia
    )
    parser.add_argument("--db", type=Path, default=RUTA_DB)
    parser.add_argument(
        "-v", "--detalle", action="store_true", help="registra cada carga"
    )
    args = parser.parse_args(argv)

    configurar_logging(logging.DEBUG if args.detalle else logging.INFO)
    config = Config(paginas=args.paginas, concurrencia=args.concurrencia)

    inicio = time.perf_counter()
    resumen = MODOS[args.modo](args.db, config)
    segundos = time.perf_counter() - inicio

    print(
        f"{resumen.modo}: {resumen.citas} citas y {resumen.autores} autores "
        f"en {segundos:.2f} s, {len(resumen.fallos)} fallos"
    )
    return 1 if resumen.fallos else 0


if __name__ == "__main__":
    sys.exit(main())
