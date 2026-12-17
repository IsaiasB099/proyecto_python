"""Interfaz de línea de comandos: indexar y buscar."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from buscador.indice import (
    ErrorIndice,
    cargar_indice,
    guardar_indice,
    indexar_carpeta,
)
from buscador.ranking import buscar
from buscador.texto import extraer_terminos

INDICE_POR_DEFECTO = Path("indice.json")


def _entero_positivo(valor: str) -> int:
    """Valida el argumento -k."""
    try:
        numero = int(valor)
    except ValueError:
        numero = 0
    if numero < 1:
        raise argparse.ArgumentTypeError(f"debe ser un entero positivo: {valor}")
    return numero


def crear_parser() -> argparse.ArgumentParser:
    """Define los comandos y sus argumentos."""
    parser = argparse.ArgumentParser(
        prog="buscador", description="Motor de búsqueda TF-IDF para archivos .txt"
    )
    comandos = parser.add_subparsers(dest="comando", required=True)

    indexar = comandos.add_parser("indexar", help="indexa los .txt de una carpeta")
    indexar.add_argument("carpeta", type=Path)

    consulta = comandos.add_parser("buscar", help="busca en un índice ya creado")
    consulta.add_argument("consulta")
    consulta.add_argument(
        "-k", type=_entero_positivo, default=5, help="cantidad máxima de resultados"
    )

    for comando in (indexar, consulta):
        comando.add_argument(
            "--indice",
            type=Path,
            default=INDICE_POR_DEFECTO,
            help="archivo del índice (por defecto: %(default)s)",
        )
    return parser


def _ejecutar_indexar(carpeta: Path, ruta_indice: Path) -> None:
    indice = indexar_carpeta(carpeta)
    guardar_indice(indice, ruta_indice)
    print(
        f"{len(indice.documentos)} documentos y {len(indice.postings)} términos "
        f"indexados en {ruta_indice}"
    )


def _ejecutar_buscar(consulta: str, k: int, ruta_indice: Path) -> None:
    indice = cargar_indice(ruta_indice)
    terminos = list(extraer_terminos(consulta))
    if not terminos:
        # No es lo mismo que "sin resultados": acá hay que cambiar la consulta.
        print("La consulta no tiene términos útiles: probá con palabras más concretas.")
        return
    resultados = buscar(indice, terminos, k)
    if not resultados:
        print("Sin resultados.")
        return
    for posicion, (documento, puntaje) in enumerate(resultados, start=1):
        print(f"{posicion}. {documento}  ({puntaje:.3f})")


def main(argumentos: Sequence[str] | None = None) -> int:
    """Ejecuta el comando pedido y devuelve el código de salida."""
    opciones = crear_parser().parse_args(argumentos)
    try:
        if opciones.comando == "indexar":
            _ejecutar_indexar(opciones.carpeta, opciones.indice)
        else:
            _ejecutar_buscar(opciones.consulta, opciones.k, opciones.indice)
    except ErrorIndice as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
