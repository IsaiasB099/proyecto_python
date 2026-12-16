"""Pruebas de la IA."""

import random

import pytest

from tres_en_raya.ia import mejor_jugada
from tres_en_raya.tablero import Tablero, rival


@pytest.mark.parametrize(
    ("filas", "bloqueo"),
    [
        (("XX ", " O ", "   "), (0, 2)),
        (("X  ", "XO ", "   "), (2, 0)),
        (("X O", " X ", "   "), (2, 2)),
    ],
)
def test_bloquea_una_victoria_inminente(filas, bloqueo):
    assert mejor_jugada(Tablero.desde_filas(*filas), "O") == bloqueo


def test_prefiere_ganar_antes_que_bloquear():
    # Bloquear sería (0, 2), pero en (1, 2) gana ya mismo.
    assert mejor_jugada(Tablero.desde_filas("XX ", "OO ", "X  "), "O") == (1, 2)


def test_gana_lo_antes_posible():
    # (0, 1) también lleva a ganar, pero una jugada más tarde. Sin premiar
    # la rapidez elegiría esa, porque la encuentra primero.
    assert mejor_jugada(Tablero.desde_filas("X  ", "OX ", "O  "), "X") == (2, 2)


def test_no_modifica_el_tablero():
    tablero = Tablero.desde_filas("X  ", " O ", "  X")
    antes = tablero.estado()

    mejor_jugada(tablero, "O")

    assert tablero.estado() == antes


def test_partida_terminada():
    with pytest.raises(ValueError, match="terminó"):
        mejor_jugada(Tablero.desde_filas("XXX", "OO ", "   "), "O")


@pytest.mark.parametrize("ia", ["X", "O"])
def test_no_pierde_contra_jugadas_al_azar(ia):
    # Semilla fija: si alguna vez falla, la misma partida se puede repetir.
    azar = random.Random(15)
    # 50 partidas por ficha, 100 en total.
    for _ in range(50):
        tablero = Tablero()
        turno = "X"
        while not tablero.terminado():
            if turno == ia:
                casilla = mejor_jugada(tablero, ia)
            else:
                casilla = azar.choice(tablero.casillas_libres())
            tablero.jugar(*casilla, turno)
            turno = rival(turno)
        assert tablero.ganador() != rival(ia)


def test_ia_contra_ia_empata():
    tablero = Tablero()
    turno = "X"
    while not tablero.terminado():
        tablero.jugar(*mejor_jugada(tablero, turno), turno)
        turno = rival(turno)

    assert tablero.hay_empate()
