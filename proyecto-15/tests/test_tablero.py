"""Pruebas de las reglas con tableros armados a mano."""

import pytest

from tres_en_raya.tablero import JugadaInvalida, Tablero


@pytest.mark.parametrize(
    ("filas", "ganador"),
    [
        (("XXX", "OO ", "   "), "X"),
        (("XX ", "OOO", "X  "), "O"),
        (("OO ", "   ", "XXX"), "X"),
        (("XO ", "XO ", "X  "), "X"),
        (("XO ", "XO ", " OX"), "O"),
        (("O X", "O X", "  X"), "X"),
        (("XO ", "OX ", "  X"), "X"),
        (("XXO", "XO ", "O  "), "O"),
    ],
)
def test_victoria_en_cada_linea(filas, ganador):
    tablero = Tablero.desde_filas(*filas)

    assert tablero.ganador() == ganador
    assert tablero.terminado()
    assert not tablero.hay_empate()


def test_empate():
    tablero = Tablero.desde_filas("XOX", "XOO", "OXX")

    assert tablero.ganador() is None
    assert tablero.hay_empate()
    assert tablero.terminado()


def test_victoria_con_tablero_lleno_no_es_empate():
    tablero = Tablero.desde_filas("XOX", "OXO", "OXX")

    assert tablero.casillas_libres() == []
    assert tablero.ganador() == "X"
    assert not tablero.hay_empate()


def test_tablero_nuevo():
    tablero = Tablero()

    assert len(tablero.casillas_libres()) == 9
    assert tablero.ganador() is None
    assert not tablero.terminado()


def test_jugar_marca_una_sola_casilla():
    tablero = Tablero()

    tablero.jugar(1, 2, "X")

    assert tablero.ver(1, 2) == "X"
    assert len(tablero.casillas_libres()) == 8


def test_casilla_ocupada():
    tablero = Tablero.desde_filas("X  ", "   ", "   ")

    with pytest.raises(JugadaInvalida, match="ocupada"):
        tablero.jugar(0, 0, "O")

    assert tablero.ver(0, 0) == "X"


@pytest.mark.parametrize(("fila", "columna"), [(-1, 0), (0, -1), (3, 0), (0, 3)])
def test_casilla_fuera_del_tablero(fila, columna):
    with pytest.raises(JugadaInvalida, match="fuera"):
        Tablero().jugar(fila, columna, "X")


def test_no_se_juega_con_la_partida_terminada():
    tablero = Tablero.desde_filas("XXX", "OO ", "   ")

    with pytest.raises(JugadaInvalida, match="terminó"):
        tablero.jugar(2, 2, "O")


def test_ficha_desconocida():
    with pytest.raises(JugadaInvalida, match="ficha"):
        Tablero().jugar(0, 0, "Z")


def test_deshacer():
    tablero = Tablero.desde_filas("X  ", "   ", "   ")

    tablero.deshacer(0, 0)

    assert tablero.estado() == Tablero().estado()


@pytest.mark.parametrize(
    "filas", [("XO ", "   "), ("XO", "   ", "   "), ("XZ ", "   ", "   ")]
)
def test_desde_filas_rechaza_tableros_mal_armados(filas):
    with pytest.raises(ValueError):
        Tablero.desde_filas(*filas)
