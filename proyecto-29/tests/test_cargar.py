"""Pruebas de la carga en SQLite."""

import sqlite3
from pathlib import Path

import pytest

from etl.cargar import abrir, guardar
from etl.transformar import Autor, Cita

CITA = Cita("Hola", "Nombre en la cita", "ana", ("amor", "vida"))
FICHA = Autor("ana", "Ana", "1900-01-01", "Asunción", "Escritora.")


@pytest.mark.parametrize("orden", [([CITA], FICHA), (FICHA, [CITA])])
def test_la_ficha_gana_en_cualquier_orden(tmp_path: Path, orden: tuple) -> None:
    with abrir(tmp_path / "etl.db") as conexion:
        for elemento in orden:
            guardar(conexion, elemento)
        fila = conexion.execute("SELECT nombre, nacimiento FROM autores").fetchall()
    assert fila == [("Ana", "1900-01-01")]


def test_actualiza_las_etiquetas_quitadas(tmp_path: Path) -> None:
    with abrir(tmp_path / "etl.db") as conexion:
        guardar(conexion, [CITA])
        guardar(conexion, [Cita(CITA.texto, CITA.autor, "ana", ("vida",))])
        filas = conexion.execute(
            "SELECT nombre FROM etiquetas JOIN cita_etiqueta ON etiqueta_id = id"
        ).fetchall()
    assert filas == [("vida",)]


def test_un_error_revierte_el_elemento_completo(tmp_path: Path) -> None:
    invalida = Cita(None, "Ana", "ana", ())  # type: ignore[arg-type]
    with abrir(tmp_path / "etl.db") as conexion:
        with pytest.raises(sqlite3.IntegrityError):
            guardar(conexion, [CITA, invalida])
        assert conexion.execute("SELECT count(*) FROM citas").fetchone() == (0,)
