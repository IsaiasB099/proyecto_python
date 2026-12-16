"""Pruebas de la validación de movimientos."""

from datetime import date
from decimal import Decimal

import pytest

from gastos.modelos import (
    Movimiento,
    MovimientoInvalidoError,
    Tipo,
    parsear_fecha,
    parsear_monto,
)

FECHA = date(2026, 3, 10)


@pytest.mark.parametrize(
    ("texto", "esperado"),
    [("1500", "1500"), ("1500,50", "1500.50"), (" 0.1 ", "0.1")],
)
def test_acepta_montos_validos(texto: str, esperado: str) -> None:
    assert parsear_monto(texto) == Decimal(esperado)


@pytest.mark.parametrize(
    "texto",
    ["", "abc", "-5", "0", "0,00", "1.500", "1e5", "NaN", "Infinity", "9" * 40],
)
def test_rechaza_montos_invalidos(texto: str) -> None:
    with pytest.raises(MovimientoInvalidoError):
        parsear_monto(texto)


@pytest.mark.parametrize("texto", ["", "2026-02-30", "2026-13-01", "10/03/2026"])
def test_rechaza_fechas_invalidas(texto: str) -> None:
    with pytest.raises(MovimientoInvalidoError):
        parsear_fecha(texto)


def test_acepta_el_29_de_febrero_solo_en_bisiestos() -> None:
    assert parsear_fecha("2024-02-29") == date(2024, 2, 29)
    with pytest.raises(MovimientoInvalidoError):
        parsear_fecha("2026-02-29")


@pytest.mark.parametrize("monto", ["-1", "0", "1.234", "NaN"])
def test_no_se_puede_crear_con_monto_invalido(monto: str) -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(Tipo.GASTO, Decimal(monto), "comida", FECHA)


def test_no_se_puede_crear_sin_categoria() -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(Tipo.GASTO, Decimal(1), "   ", FECHA)


def test_normaliza_la_categoria() -> None:
    assert Movimiento(Tipo.GASTO, Decimal(1), " Comida ", FECHA).categoria == "comida"


def test_str_muestra_signo_y_formato_local() -> None:
    movimiento = Movimiento(Tipo.GASTO, Decimal("1234.5"), "comida", FECHA, "Súper")
    assert str(movimiento).split() == ["2026-03-10", "-1.234,50", "comida", "Súper"]
