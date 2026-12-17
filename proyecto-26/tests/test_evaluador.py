"""Pruebas del evaluador y de los programas de ejemplo."""

import math
from pathlib import Path

import pytest

from minilang.errores import ErrorEjecucion
from minilang.evaluador import Evaluador, Valor, evaluar
from minilang.parser import parsear

EJEMPLOS = Path(__file__).parent.parent / "ejemplos"


def correr(fuente: str) -> list[str]:
    """Ejecuta un programa y devuelve lo que imprimió."""
    lineas: list[str] = []
    Evaluador(salida=lineas.append).ejecutar(parsear(fuente))
    return lineas


@pytest.mark.parametrize(
    ("fuente", "esperado"),
    [
        ("2 + 3 * (4 - 1)", 11),
        ("10 - 4 - 3", 3),
        ("7 / 2", 3.5),
        ("7 % 3", 1),
        ("--5", 5),
        ("1 + 1 == 2", True),
        ("1 != 1", False),
        ("not true or true", True),
    ],
)
def test_expresiones(fuente: str, esperado: Valor) -> None:
    resultado = evaluar(fuente)
    assert resultado == esperado
    assert type(resultado) is type(esperado)


@pytest.mark.parametrize("n", [0, 1, 5, 20])
def test_factorial_con_while(n: int) -> None:
    programa = f"""
    n = {n}
    r = 1
    while n > 0 {{
        r = r * n
        n = n - 1
    }}
    r
    """
    assert evaluar(programa) == math.factorial(n)


@pytest.mark.parametrize(("x", "esperado"), [(-1, "1"), (0, "2"), (1, "3")])
def test_if_else(x: int, esperado: str) -> None:
    fuente = (
        f"x = {x}\n"
        "if x < 0 { print(1) } else if x == 0 { print(2) } else { print(3) }"
    )
    assert correr(fuente) == [esperado]


def test_and_y_or_no_evaluan_de_mas() -> None:
    assert evaluar("false and 1 / 0 > 1") is False
    assert evaluar("true or 1 / 0 > 1") is True


def test_print_usa_la_escritura_del_lenguaje() -> None:
    assert correr("print(true); print(1.5)") == ["true", "1.5"]


def test_las_variables_persisten_entre_ejecuciones() -> None:
    evaluador = Evaluador()
    evaluador.ejecutar(parsear("x = 2"))
    assert evaluador.ejecutar(parsear("x * 3")) == 6


@pytest.mark.parametrize(
    ("fuente", "linea", "columna", "mensaje"),
    [
        ("x = 1\nx + y", 2, 5, "no está definida"),
        ("10 / 0", 1, 4, "división por cero"),
        ("5 % 0", 1, 3, "división por cero"),
        ("1 + true", 1, 3, "necesita números"),
        ("-true", 1, 1, "necesita números"),
        ("1 < 2 < 3", 1, 7, "necesita números"),
        ("1 == true", 1, 3, "no se puede comparar"),
        ("if 5 { }", 1, 4, "booleano"),
        ("1 and true", 1, 1, "booleano"),
        ("x = 10\nwhile x < 1" + "0" * 400 + " { x = x * x }\nx / 2", 3, 3, "grande"),
        (
            "x = 10\nwhile x < 1" + "0" * 4200 + " { x = x * x }\nprint(x)",
            3, 1, "largo",
        ),
        ("1" + " + 1" * 5000, 1, 1, "anidado"),
    ],
)
def test_errores_de_ejecucion(
    fuente: str, linea: int, columna: int, mensaje: str
) -> None:
    with pytest.raises(ErrorEjecucion, match=mensaje) as info:
        correr(fuente)
    assert (info.value.linea, info.value.columna) == (linea, columna)


@pytest.mark.parametrize(
    ("archivo", "esperado"),
    [
        ("factorial.ml", [120]),
        ("fibonacci.ml", [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]),
        ("primos.ml", [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]),
    ],
)
def test_ejemplos(archivo: str, esperado: list[int]) -> None:
    fuente = (EJEMPLOS / archivo).read_text(encoding="utf-8")
    assert correr(fuente) == [str(n) for n in esperado]
