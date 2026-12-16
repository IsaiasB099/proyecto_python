"""Interfaz de línea de comandos."""

import argparse
import sqlite3
import sys
from collections.abc import Sequence
from contextlib import closing
from pathlib import Path

from notas import repositorio
from notas.db import conectar
from notas.repositorio import Nota

RUTA_POR_DEFECTO = Path("notas.db")
ID_MAXIMO = 2**63 - 1  # el entero más grande que admite SQLite


def id_nota(texto: str) -> int:
    """Valida que un argumento pueda ser el id de una nota."""
    try:
        numero = int(texto)
    except ValueError:
        numero = 0
    if not 1 <= numero <= ID_MAXIMO:
        raise argparse.ArgumentTypeError(f"id no válido: {texto!r}")
    return numero


def texto_no_vacio(texto: str) -> str:
    """Rechaza textos vacíos o formados solo por espacios."""
    texto = texto.strip()
    if not texto:
        raise argparse.ArgumentTypeError("no puede estar vacío")
    return texto


def crear_parser() -> argparse.ArgumentParser:
    """Define los subcomandos y sus argumentos."""
    parser = argparse.ArgumentParser(
        prog="notas", description="Guarda y busca notas en una base SQLite."
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=RUTA_POR_DEFECTO,
        metavar="RUTA",
        help="archivo de la base (por defecto: %(default)s)",
    )
    comandos = parser.add_subparsers(dest="comando", required=True)

    add = comandos.add_parser("add", help="agrega una nota")
    add.add_argument("texto", type=texto_no_vacio)
    add.add_argument(
        "--tag",
        dest="etiquetas",
        type=texto_no_vacio,
        action="append",
        default=[],
        metavar="ETIQUETA",
        help="etiqueta de la nota; se puede repetir",
    )

    comandos.add_parser("list", help="muestra todas las notas")

    search = comandos.add_parser("search", help="busca por texto, etiqueta o ambos")
    search.add_argument("texto", type=texto_no_vacio, nargs="?")
    search.add_argument(
        "--tag", dest="etiqueta", type=texto_no_vacio, metavar="ETIQUETA"
    )

    delete = comandos.add_parser("delete", help="borra una nota")
    delete.add_argument("id", type=id_nota)

    tag = comandos.add_parser("tag", help="agrega etiquetas a una nota")
    tag.add_argument("id", type=id_nota)
    tag.add_argument("etiquetas", type=texto_no_vacio, nargs="+", metavar="etiqueta")
    return parser


def formatear_nota(nota: Nota) -> str:
    """Arma la línea que representa una nota."""
    etiquetas = "".join(f" #{nombre}" for nombre in nota.etiquetas)
    return f"[{nota.id}] {nota.creada_en}  {nota.texto}{etiquetas}"


def mostrar(notas: Sequence[Nota]) -> None:
    """Imprime las notas, o un aviso si no hay ninguna."""
    if not notas:
        print("No hay notas para mostrar.")
    for nota in notas:
        print(formatear_nota(nota))


def ejecutar(conexion: sqlite3.Connection, args: argparse.Namespace) -> None:
    """Llama a la operación que corresponde al subcomando."""
    match args.comando:
        case "add":
            nota_id = repositorio.agregar(conexion, args.texto, args.etiquetas)
            print(f"Nota {nota_id} guardada.")
        case "list":
            mostrar(repositorio.listar(conexion))
        case "search":
            mostrar(repositorio.buscar(conexion, args.texto, args.etiqueta))
        case "delete":
            repositorio.eliminar(conexion, args.id)
            print(f"Nota {args.id} borrada.")
        case "tag":
            repositorio.etiquetar(conexion, args.id, args.etiquetas)
            print(f"Nota {args.id} etiquetada.")


def main(argumentos: Sequence[str] | None = None) -> int:
    """Ejecuta el programa y devuelve el código de salida."""
    parser = crear_parser()
    args = parser.parse_args(argumentos)
    if args.comando == "search" and args.texto is None and args.etiqueta is None:
        parser.error("search necesita un texto, --tag o ambos")
    try:
        # "with conexion" solo maneja transacciones; closing es quien la cierra.
        with closing(conectar(args.db)) as conexion:
            ejecutar(conexion, args)
    except (repositorio.NotaNoEncontrada, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except sqlite3.Error as error:
        print(f"Error con la base {args.db}: {error}", file=sys.stderr)
        return 1
    return 0
