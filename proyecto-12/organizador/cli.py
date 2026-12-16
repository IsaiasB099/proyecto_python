"""Interfaz de línea de comandos del organizador."""

import argparse
import logging
import sys
from collections.abc import Sequence
from pathlib import Path

from organizador.mover import Movimiento, ejecutar, planificar
from organizador.reglas import ReglasInvalidasError, cargar_reglas

# Relativas al proyecto para que no dependan de la carpeta actual.
RAIZ = Path(__file__).resolve().parent.parent
RUTA_REGLAS = RAIZ / "reglas.json"
RUTA_LOG = RAIZ / "organizador.log"


def crear_parser() -> argparse.ArgumentParser:
    """Define los argumentos del programa."""
    parser = argparse.ArgumentParser(
        prog="organizador",
        description="Ordena los archivos de una carpeta en subcarpetas por tipo.",
    )
    parser.add_argument("carpeta", type=Path, help="carpeta a ordenar")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="muestra qué haría, sin mover nada",
    )
    parser.add_argument(
        "--reglas", type=Path, default=RUTA_REGLAS, help="archivo JSON de reglas"
    )
    parser.add_argument(
        "--log", type=Path, default=RUTA_LOG, help="archivo de registro"
    )
    return parser


def abrir_log(ruta: Path) -> logging.Handler:
    """Conecta el logger del paquete con el archivo de registro."""
    handler = logging.FileHandler(ruta, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger = logging.getLogger("organizador")
    logger.setLevel(logging.INFO)
    logger.addHandler(handler)
    return handler


def ejecutar_con_log(plan: list[Movimiento], ruta_log: Path) -> int:
    """Ejecuta el plan registrándolo. Devuelve el código de salida."""
    # Se abre antes de mover: sin registro no se toca ningún archivo.
    handler = abrir_log(ruta_log)
    try:
        hechos, fallidos = ejecutar(plan)
    finally:
        logging.getLogger("organizador").removeHandler(handler)
        handler.close()

    for movimiento in hechos:
        print(describir(movimiento))
    for movimiento in fallidos:
        print(f"Error: no se pudo mover {movimiento.origen.name}", file=sys.stderr)
    print(f"Archivos movidos: {len(hechos)}. Con error: {len(fallidos)}.")
    print(f"Registro: {ruta_log}")
    return 1 if fallidos else 0


def describir(movimiento: Movimiento) -> str:
    """Resume un movimiento en una línea, por ejemplo 'a.jpg -> Imágenes/a.jpg'."""
    destino = movimiento.destino
    return f"{movimiento.origen.name} -> {destino.parent.name}/{destino.name}"


def main(argumentos: Sequence[str] | None = None) -> int:
    """Ejecuta el programa. Devuelve el código de salida."""
    parser = crear_parser()
    args = parser.parse_args(argumentos)
    carpeta = args.carpeta.resolve()
    if not carpeta.is_dir():
        parser.error(f"no existe la carpeta: {args.carpeta}")

    try:
        reglas = cargar_reglas(args.reglas)
    except (ReglasInvalidasError, OSError) as error:
        parser.error(f"no se pudieron cargar las reglas de {args.reglas}: {error}")

    # Si el log o las reglas están en la carpeta a ordenar, se dejan ahí.
    excluidos = {args.log.resolve(), args.reglas.resolve()}
    try:
        plan = planificar(carpeta, reglas, excluidos)
        if not plan:
            print("No hay archivos para ordenar.")
            return 0
        if args.dry_run:
            for movimiento in plan:
                print(describir(movimiento))
            print(f"Simulación: se moverían {len(plan)} archivos.")
            return 0
        return ejecutar_con_log(plan, args.log)
    except OSError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
