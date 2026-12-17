"""Pruebas del analizador léxico."""

import pytest

from minilang.errores import ErrorLexico
from minilang.lexer import tokenizar
from minilang.tokens import TipoToken as T


def tipos(fuente: str) -> list[T]:
    return [token.tipo for token in tokenizar(fuente)]


def test_texto_vacio_solo_tiene_fin() -> None:
    assert tipos("") == [T.FIN]


def test_numeros() -> None:
    entero, decimal, _ = tokenizar("42 3.14")
    assert entero.valor == 42 and isinstance(entero.valor, int)
    assert decimal.valor == 3.14


def test_distingue_palabras_reservadas_de_nombres() -> None:
    assert tipos("if iffy while año_1") == [
        T.IF, T.IDENTIFICADOR, T.WHILE, T.IDENTIFICADOR, T.FIN,
    ]


def test_operadores_de_dos_caracteres() -> None:
    assert tipos("<= < == = != >=") == [
        T.MENOR_IGUAL, T.MENOR, T.IGUAL, T.ASIGNAR, T.DISTINTO, T.MAYOR_IGUAL, T.FIN,
    ]


def test_posiciones() -> None:
    posiciones = [(t.linea, t.columna) for t in tokenizar("a = 1\n  b")]
    assert posiciones == [(1, 1), (1, 3), (1, 5), (1, 6), (2, 3), (2, 4)]


def test_comentario_no_se_come_el_fin_de_linea() -> None:
    assert tipos("1 # nota\n2") == [T.NUMERO, T.SEPARADOR, T.NUMERO, T.FIN]


def test_ignora_saltos_de_linea_entre_parentesis() -> None:
    assert T.SEPARADOR not in tipos("(1 +\n2)")


@pytest.mark.parametrize(
    ("fuente", "linea", "columna"),
    [
        ("a = 1\nb = $", 2, 5),
        ("12abc", 1, 1),
        ("1.", 1, 3),
        ("²", 1, 1),
        ("!", 1, 1),
        ("9" * 5000, 1, 1),
    ],
)
def test_errores_con_posicion(fuente: str, linea: int, columna: int) -> None:
    with pytest.raises(ErrorLexico) as info:
        tokenizar(fuente)
    assert (info.value.linea, info.value.columna) == (linea, columna)
