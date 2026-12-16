"""Pruebas de limpieza y resúmenes."""

import pandas as pd
import pytest

from informes import ErrorInforme
from informes.lectura import COLUMNAS
from informes.transformacion import limpiar, resumir_por_mes, resumir_por_producto, unir


def crudo(*filas: tuple[str | None, ...]) -> pd.DataFrame:
    """Arma una tabla de texto como la que entrega la lectura."""
    return pd.DataFrame(filas, columns=COLUMNAS, dtype=object)


def test_acepta_dos_formatos_de_fecha_sin_confundir_dia_y_mes() -> None:
    ventas, descartadas = limpiar(
        crudo(("2026-04-03", "Mouse", "1", "10"), ("03/04/2026", "Mouse", "1", "10"))
    )
    assert list(ventas["fecha"]) == [pd.Timestamp(2026, 4, 3)] * 2
    assert descartadas == 0


def test_convierte_tipos_y_calcula_total() -> None:
    ventas, _ = limpiar(crudo(("2026-01-01", "  Mouse   USB ", " 3 ", "10.50")))
    fila = ventas.iloc[0]
    assert fila["producto"] == "Mouse USB"
    assert ventas["cantidad"].dtype == "int64"
    assert fila["total"] == 31.5


@pytest.mark.parametrize(
    "invalida",
    [
        ("", "Mouse", "1", "10"),
        ("31/02/2026", "Mouse", "1", "10"),
        ("2026-01-01", "  ", "1", "10"),
        ("2026-01-01", "Mouse", "", "10"),
        ("2026-01-01", "Mouse", "dos", "10"),
        ("2026-01-01", "Mouse", "0", "10"),
        ("2026-01-01", "Mouse", "-1", "10"),
        ("2026-01-01", "Mouse", "1", None),
        ("2026-01-01", "Mouse", "1", "150.000"),
    ],
)
def test_descarta_filas_invalidas(invalida: tuple[str | None, ...]) -> None:
    ventas, descartadas = limpiar(crudo(invalida, ("2026-01-01", "Teclado", "1", "5")))
    assert list(ventas["producto"]) == ["Teclado"]
    assert descartadas == 1


def test_conserva_ventas_repetidas() -> None:
    venta = crudo(("2026-01-01", "Mouse", "1", "10"))
    ventas, _ = limpiar(unir([venta, venta]))
    assert len(ventas) == 2


def test_sin_ventas_validas_da_error() -> None:
    with pytest.raises(ErrorInforme, match="ninguna venta válida"):
        limpiar(crudo(("", "", "", "")))


def test_resumenes() -> None:
    ventas, _ = limpiar(
        crudo(
            ("2026-01-05", "Mouse", "2", "10"),
            ("2026-01-20", "Monitor", "1", "100"),
            ("2026-03-01", "Mouse", "3", "10"),
        )
    )
    assert resumir_por_producto(ventas).values.tolist() == [
        ["Monitor", 1, 100],
        ["Mouse", 5, 50],
    ]
    # Febrero no tuvo ventas, pero igual aparece.
    assert resumir_por_mes(ventas).values.tolist() == [
        ["2026-01", 3, 120],
        ["2026-02", 0, 0],
        ["2026-03", 3, 30],
    ]
