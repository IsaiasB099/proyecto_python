"""Pruebas de la tabla y del código de salida."""

import pytest
from rich.console import Console

import main as programa
from clima.modelos import Origen, Resultado
from clima.vista import describir_antiguedad, mostrar


@pytest.mark.parametrize(
    ("segundos", "texto"),
    [
        (30, "hace menos de 1 min"),
        (300, "hace 5 min"),
        (7200, "hace 2 h"),
        (86400, "hace 1 día"),
        (200000, "hace 2 días"),
    ],
)
def test_describir_antiguedad(segundos, texto):
    assert describir_antiguedad(segundos) == texto


def test_la_tabla_muestra_datos_antiguedad_y_errores(clima):
    consola = Console(width=140, record=True)
    mostrar(
        [
            Resultado("asu", Origen.RESPALDO, clima, 7200, "sin conexión"),
            Resultado("[red]rara", Origen.ERROR, error="ciudad no encontrada"),
        ],
        consola,
    )
    salida = consola.export_text()
    for texto in ("Asunción", "31.5 °C", "12 km/h", "vie 22/35 °C, tormenta",
                  "hace 2 h", "sin conexión", "[red]rara", "no encontrada"):
        assert texto in salida


@pytest.mark.parametrize(("hay_datos", "codigo"), [(True, 0), (False, 1)])
def test_codigo_de_salida(monkeypatch, clima, hay_datos, codigo):
    async def consultar(ciudades, ttl):
        assert ciudades == ["madrid", "Tokio"]
        if hay_datos:
            return [Resultado("Madrid", Origen.EN_VIVO, clima)]
        return [Resultado("Madrid", Origen.ERROR, error="x")]

    monkeypatch.setattr(programa, "consultar", consultar)
    assert programa.main(["Madrid", "Tokio", "madrid"]) == codigo


@pytest.mark.parametrize("argumentos", [["--ttl", "-1"], ["--ttl", "nan"], [" "]])
def test_argumentos_invalidos(argumentos):
    with pytest.raises(SystemExit):
        programa.leer_argumentos(argumentos)
