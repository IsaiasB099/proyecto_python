"""Pruebas del parser: se compara el AST en forma prefija."""

import pytest

from minilang.errores import ErrorSintaxis, mostrar_error
from minilang.parser import parsear


@pytest.mark.parametrize(
    ("fuente", "esperado"),
    [
        ("2 + 3 * (4 - 1)", "(+ 2 (* 3 (- 4 1)))"),
        ("10 - 4 - 3", "(- (- 10 4) 3)"),
        ("8 / 4 * 2", "(* (/ 8 4) 2)"),
        ("-2 * 3", "(* (- 2) 3)"),
        ("1 + 2 < 3 * 4", "(< (+ 1 2) (* 3 4))"),
        ("a or b and not c == d", "(or a (and b (not (== c d))))"),
    ],
)
def test_precedencia_y_asociatividad(fuente: str, esperado: str) -> None:
    assert str(parsear(fuente)) == esperado


@pytest.mark.parametrize(
    ("fuente", "esperado"),
    [
        ("", ""),
        ("x = 1; print(x)", "(= x 1)\n(print x)"),
        ("while a { b = 1\n\n c = 2 }", "(while a {(= b 1) (= c 2)})"),
        ("if a { 1 }\nelse { 2 }", "(if a {1} {2})"),
        ("if a { 1 } else if b { 2 } else { 3 }", "(if a {1} {(if b {2} {3})})"),
        ("if a { }\n\nb", "(if a {})\nb"),
    ],
)
def test_sentencias(fuente: str, esperado: str) -> None:
    assert str(parsear(fuente)) == esperado


@pytest.mark.parametrize(
    ("fuente", "linea", "columna"),
    [
        ("x = 1\ny = * 2", 2, 5),
        ("(1 + 2", 1, 7),
        ("1 2", 1, 3),
        ("while true {\n  x = 1\n", 3, 1),
        ("if x = 1 { }", 1, 6),
        ("else { }", 1, 1),
        ("}", 1, 1),
        ("1 +\n2", 1, 4),
    ],
)
def test_error_de_sintaxis_indica_posicion(
    fuente: str, linea: int, columna: int
) -> None:
    with pytest.raises(ErrorSintaxis) as info:
        parsear(fuente)
    assert (info.value.linea, info.value.columna) == (linea, columna)
    assert f"línea {linea}, columna {columna}" in str(info.value)
    # También con errores al final del texto tiene que poder mostrarse la marca.
    assert mostrar_error(info.value, fuente).endswith("^")


def test_marca_debajo_de_la_columna() -> None:
    fuente = "x = )"
    with pytest.raises(ErrorSintaxis) as info:
        parsear(fuente)
    _, linea, marca = mostrar_error(info.value, fuente).split("\n")
    assert linea[marca.index("^")] == ")"


def test_anidamiento_excesivo() -> None:
    with pytest.raises(ErrorSintaxis, match="demasiado anidado"):
        parsear("(" * 5000 + "1" + ")" * 5000)
