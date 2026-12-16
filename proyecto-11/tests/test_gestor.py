"""Pruebas del resumen mensual y los filtros."""

from datetime import date
from decimal import Decimal

import pytest

from gastos.gestor import Gestor
from gastos.modelos import Movimiento, Tipo

SUELDO = Movimiento(Tipo.INGRESO, Decimal("1000"), "sueldo", date(2026, 3, 1))
SUPER = Movimiento(Tipo.GASTO, Decimal("100.10"), "Comida", date(2026, 3, 5))
CENA = Movimiento(Tipo.GASTO, Decimal("50.20"), "comida", date(2026, 3, 31))
BUS = Movimiento(Tipo.GASTO, Decimal("20"), "transporte", date(2026, 4, 1))
OTRO_ANIO = Movimiento(Tipo.GASTO, Decimal("7"), "comida", date(2025, 3, 5))


@pytest.fixture
def gestor() -> Gestor:
    """Un gestor con datos conocidos, cargados fuera de orden."""
    return Gestor([BUS, CENA, SUELDO, OTRO_ANIO, SUPER])


def test_mes_sin_movimientos_tiene_balance_cero(gestor: Gestor) -> None:
    resumen = gestor.resumen_mensual(2026, 1)
    assert resumen.balance == 0
    assert resumen.ingresos == {}
    assert resumen.gastos == {}


def test_resumen_con_datos_conocidos(gestor: Gestor) -> None:
    resumen = gestor.resumen_mensual(2026, 3)
    assert resumen.ingresos == {"sueldo": Decimal("1000")}
    assert resumen.gastos == {"comida": Decimal("150.30")}
    assert resumen.balance == Decimal("849.70")


def test_balance_puede_ser_negativo(gestor: Gestor) -> None:
    assert gestor.resumen_mensual(2026, 4).balance == Decimal("-20")


def test_agregar_se_refleja_en_el_resumen(gestor: Gestor) -> None:
    gestor.agregar(Movimiento(Tipo.INGRESO, Decimal(50), "venta", date(2026, 4, 2)))
    assert gestor.resumen_mensual(2026, 4).balance == Decimal("30")


def test_sin_filtros_devuelve_todo_por_fecha(gestor: Gestor) -> None:
    assert gestor.filtrar() == [OTRO_ANIO, SUELDO, SUPER, CENA, BUS]


def test_el_rango_incluye_los_extremos(gestor: Gestor) -> None:
    assert gestor.filtrar(date(2026, 3, 5), date(2026, 3, 31)) == [SUPER, CENA]


def test_filtra_por_categoria_sin_distinguir_mayusculas(gestor: Gestor) -> None:
    assert gestor.filtrar(categoria="COMIDA") == [OTRO_ANIO, SUPER, CENA]


def test_combina_fecha_y_categoria(gestor: Gestor) -> None:
    assert gestor.filtrar(desde=date(2026, 3, 6), categoria="comida") == [CENA]


def test_rechaza_un_rango_invertido(gestor: Gestor) -> None:
    with pytest.raises(ValueError):
        gestor.filtrar(date(2026, 4, 1), date(2026, 3, 1))
