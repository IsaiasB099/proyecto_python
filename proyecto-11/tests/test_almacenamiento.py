"""Pruebas de lectura y escritura del CSV."""

from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from gastos.almacenamiento import (
    ArchivoCorruptoError,
    cargar_movimientos,
    guardar_movimientos,
)
from gastos.modelos import Movimiento, Tipo

ENCABEZADO = "tipo,monto,categoria,fecha,descripcion\n"


def test_sin_archivo_no_hay_movimientos(tmp_path: Path) -> None:
    assert cargar_movimientos(tmp_path / "no-existe.csv") == []


def test_reabrir_conserva_los_datos(tmp_path: Path) -> None:
    # La carpeta no existe, como en el primer uso. Las comas, comillas y
    # tildes son lo que más fácil se rompe en un CSV.
    ruta = tmp_path / "data" / "movimientos.csv"
    movimientos = [
        Movimiento(
            Tipo.GASTO, Decimal("10.5"), "café", date(2026, 3, 1), 'Dos, "grandes"'
        ),
        Movimiento(Tipo.INGRESO, Decimal("1000"), "sueldo", date(2026, 3, 2)),
    ]
    guardar_movimientos(ruta, movimientos)
    assert cargar_movimientos(ruta) == movimientos


@pytest.mark.parametrize(
    ("contenido", "linea"),
    [
        ("", 1),
        ("otra,cosa\n", 1),
        (ENCABEZADO + "gasto,10,comida,2026-03-01,\ngasto,-5,comida,2026-03-01,\n", 3),
        (ENCABEZADO + "gasto,10,comida,2026-02-30,\n", 2),
        (ENCABEZADO + "regalo,10,comida,2026-03-01,\n", 2),
        (ENCABEZADO + "gasto,10\n", 2),
    ],
    ids=["vacío", "encabezado", "monto", "fecha", "tipo", "columnas"],
)
def test_archivo_danado_indica_la_linea(
    tmp_path: Path, contenido: str, linea: int
) -> None:
    ruta = tmp_path / "movimientos.csv"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ArchivoCorruptoError, match=f"línea {linea}:"):
        cargar_movimientos(ruta)


def test_rechaza_un_archivo_que_no_es_utf8(tmp_path: Path) -> None:
    ruta = tmp_path / "movimientos.csv"
    ruta.write_bytes((ENCABEZADO + "gasto,10,café,2026-03-01,\n").encode("latin-1"))
    with pytest.raises(ArchivoCorruptoError, match="UTF-8"):
        cargar_movimientos(ruta)
