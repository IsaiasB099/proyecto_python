"""Pruebas de la CLI completa, con una base temporal."""

from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

import pytest
from typer.testing import CliRunner

from notas import __version__
from notas.cli import app, ruta_por_defecto


class Salida(NamedTuple):
    """Lo que interesa comprobar de cada ejecución."""

    exit_code: int
    stdout: str
    stderr: str


Ejecutar = Callable[..., Salida]


@pytest.fixture
def notas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Ejecutar:
    """Devuelve una función que ejecuta la CLI sin tocar los datos reales."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))

    def ejecutar(*argumentos: str) -> Salida:
        resultado = CliRunner().invoke(app, argumentos)
        return Salida(resultado.exit_code, resultado.stdout, resultado.stderr)

    return ejecutar


def test_version(notas: Ejecutar) -> None:
    resultado = notas("--version")
    assert resultado.exit_code == 0
    assert resultado.stdout == f"notas {__version__}\n"


def test_recorrido_completo(notas: Ejecutar) -> None:
    assert "Nota 1 guardada" in notas("add", "Pan", "--tag", "Casa").stdout
    assert "Nota 2 guardada" in notas("add", "Libro").stdout
    assert "Nota 2 etiquetada" in notas("tag", "2", "facu", "leer").stdout

    listado = notas("list").stdout
    assert all(parte in listado for parte in ("Pan", "#casa", "Libro", "#facu #leer"))

    encontradas = notas("search", "--tag", "casa").stdout
    assert "Pan" in encontradas
    assert "Libro" not in encontradas

    assert "Nota 1 borrada" in notas("delete", "1").stdout
    assert "Pan" not in notas("list").stdout


def test_sin_notas(notas: Ejecutar) -> None:
    assert "No hay notas" in notas("list").stdout


def test_los_corchetes_no_se_toman_como_formato(notas: Ejecutar) -> None:
    notas("add", "[red]hola[/red]", "--tag", "[b]x")
    salida = notas("list").stdout
    assert "[red]hola[/red]" in salida
    assert "#[b]x" in salida


@pytest.mark.parametrize(
    "argumentos",
    [
        ("add", "  "),
        ("add", "Nota", "--tag", " "),
        ("search",),
        ("tag", "1", ""),
        ("delete", "0"),
        ("delete", "abc"),
        ("delete", str(2**63)),
        ("inventado",),
    ],
)
def test_argumentos_no_validos(notas: Ejecutar, argumentos: tuple[str, ...]) -> None:
    assert notas(*argumentos).exit_code == 2


def test_nota_inexistente(notas: Ejecutar) -> None:
    resultado = notas("delete", "99")
    assert resultado.exit_code == 1
    assert "no existe la nota 99" in resultado.stderr


def test_db_elige_otro_archivo(notas: Ejecutar, tmp_path: Path) -> None:
    otra = tmp_path / "otra.db"
    assert notas("--db", str(otra), "add", "Aparte").exit_code == 0
    assert otra.exists()
    assert "Aparte" not in notas("list").stdout


def test_base_que_no_se_puede_abrir(notas: Ejecutar, tmp_path: Path) -> None:
    ruta = tmp_path / "no_existe" / "notas.db"
    resultado = notas("--db", str(ruta), "list")
    assert resultado.exit_code == 1
    assert "falló la base" in resultado.stderr
    assert not ruta.parent.exists()


def test_ruta_por_defecto_sin_xdg(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    esperada = tmp_path / ".local" / "share" / "notas" / "notas.db"
    assert ruta_por_defecto() == esperada
