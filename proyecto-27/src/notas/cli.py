"""Interfaz de consola: argumentos con typer y salida con rich."""

import os
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import closing, contextmanager
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table
from rich.text import Text

from notas import __version__, nucleo
from notas.nucleo import Nota

ID_MAXIMO = 2**63 - 1  # el entero más grande que admite SQLite

app = typer.Typer(
    help="Guarda y busca notas en una base SQLite.",
    no_args_is_help=True,
    add_completion=False,
)
consola = Console()
consola_errores = Console(stderr=True)


def ruta_por_defecto() -> Path:
    """Devuelve la ubicación de la base dentro de los datos del usuario."""
    # Un comando global se usa desde cualquier carpeta: si la base dependiera de
    # la carpeta actual, las notas parecerían desaparecer al cambiar de lugar.
    datos = os.environ.get("XDG_DATA_HOME")
    base = Path(datos) if datos else Path.home() / ".local" / "share"
    return base / "notas" / "notas.db"


def _no_vacio(valor: str | None) -> str | None:
    """Rechaza textos vacíos o formados solo por espacios."""
    if valor is not None and not valor.strip():
        raise typer.BadParameter("no puede estar vacío")
    return valor


def _ninguno_vacio(valores: list[str] | None) -> list[str]:
    """Aplica la misma validación a cada elemento de una lista."""
    for valor in valores or []:
        _no_vacio(valor)
    return valores or []


def _mostrar_version(pedida: bool) -> None:
    """Imprime la versión y termina, sin exigir un subcomando."""
    if pedida:
        typer.echo(f"notas {__version__}")
        raise typer.Exit


IdNota = Annotated[int, typer.Argument(min=1, max=ID_MAXIMO, help="Id de la nota.")]


@app.callback()
def principal(
    ctx: typer.Context,
    db: Annotated[
        Path | None,
        typer.Option(
            metavar="RUTA",
            help="Archivo de la base. Por defecto, ~/.local/share/notas/notas.db.",
        ),
    ] = None,
    version: Annotated[
        bool,
        # is_eager: se procesa antes que el resto de los argumentos.
        typer.Option(
            "--version",
            callback=_mostrar_version,
            is_eager=True,
            help="Muestra la versión y termina.",
        ),
    ] = False,
) -> None:
    """Guarda y busca notas en una base SQLite."""
    ctx.obj = db


@contextmanager
def _abrir(ctx: typer.Context) -> Iterator[sqlite3.Connection]:
    """Abre la base elegida y convierte los errores esperables en mensajes."""
    elegida: Path | None = ctx.obj
    ruta = elegida or ruta_por_defecto()
    try:
        if elegida is None:
            # Solo se crea la carpeta propia. Si el usuario escribió mal una
            # ruta, conviene avisarle en vez de crear carpetas inesperadas.
            ruta.parent.mkdir(parents=True, exist_ok=True)
        with closing(nucleo.conectar(ruta)) as conexion:
            yield conexion
    except (nucleo.NotaNoEncontrada, ValueError) as error:
        _salir_con_error(str(error))
    except (sqlite3.Error, OSError) as error:
        _salir_con_error(f"falló la base {ruta}: {error}")


def _salir_con_error(mensaje: str) -> None:
    """Informa el error por stderr y termina con código 1."""
    # Text evita que rich interprete corchetes del mensaje como formato.
    consola_errores.print(Text(f"Error: {mensaje}", style="red"), soft_wrap=True)
    raise typer.Exit(1)


def _mostrar(notas: Sequence[Nota]) -> None:
    """Imprime las notas en una tabla, o un aviso si no hay ninguna."""
    if not notas:
        consola.print("No hay notas para mostrar.")
        return
    tabla = Table()
    tabla.add_column("Id", justify="right", style="cyan", no_wrap=True)
    tabla.add_column("Creada", no_wrap=True)
    tabla.add_column("Nota", overflow="fold")
    tabla.add_column("Etiquetas", style="green", overflow="fold")
    for nota in notas:
        etiquetas = " ".join(f"#{nombre}" for nombre in nota.etiquetas)
        # Text: una nota que diga "[red]" se tiene que ver tal cual.
        tabla.add_row(str(nota.id), nota.creada_en, Text(nota.texto), Text(etiquetas))
    consola.print(tabla)


@app.command()
def add(
    ctx: typer.Context,
    texto: Annotated[str, typer.Argument(callback=_no_vacio, help="Texto.")],
    tag: Annotated[
        list[str] | None,
        typer.Option(
            metavar="ETIQUETA",
            callback=_ninguno_vacio,
            help="Etiqueta de la nota; se puede repetir.",
        ),
    ] = None,
) -> None:
    """Agrega una nota."""
    with _abrir(ctx) as conexion:
        nota_id = nucleo.agregar(conexion, texto, tag or [])
        consola.print(f"Nota {nota_id} guardada.")


# El nombre va aparte para no tapar la función list de Python en este módulo.
@app.command("list")
def listar(ctx: typer.Context) -> None:
    """Muestra todas las notas."""
    with _abrir(ctx) as conexion:
        _mostrar(nucleo.listar(conexion))


@app.command()
def search(
    ctx: typer.Context,
    texto: Annotated[
        str | None, typer.Argument(callback=_no_vacio, help="Texto a buscar.")
    ] = None,
    tag: Annotated[
        str | None,
        typer.Option(metavar="ETIQUETA", callback=_no_vacio, help="Etiqueta exacta."),
    ] = None,
) -> None:
    """Busca por texto, etiqueta o ambos."""
    if texto is None and tag is None:
        raise typer.BadParameter("search necesita un texto, --tag o ambos")
    with _abrir(ctx) as conexion:
        _mostrar(nucleo.buscar(conexion, texto, tag))


@app.command()
def tag(
    ctx: typer.Context,
    nota_id: IdNota,
    etiquetas: Annotated[
        list[str], typer.Argument(callback=_ninguno_vacio, help="Etiquetas a agregar.")
    ],
) -> None:
    """Agrega etiquetas a una nota."""
    with _abrir(ctx) as conexion:
        nucleo.etiquetar(conexion, nota_id, etiquetas)
        consola.print(f"Nota {nota_id} etiquetada.")


@app.command()
def delete(ctx: typer.Context, nota_id: IdNota) -> None:
    """Borra una nota, sin pedir confirmación."""
    with _abrir(ctx) as conexion:
        nucleo.eliminar(conexion, nota_id)
        consola.print(f"Nota {nota_id} borrada.")
