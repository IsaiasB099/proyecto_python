"""Pruebas de Pila contra list."""

import random

import pytest

from estructuras import Pila


def test_vacia() -> None:
    pila: Pila[int] = Pila()
    assert len(pila) == 0
    assert list(pila) == []
    assert 1 not in pila
    with pytest.raises(IndexError, match="pila"):
        pila.desapilar()
    with pytest.raises(IndexError, match="pila"):
        pila.tope()


def test_orden_y_repr() -> None:
    pila = Pila([1, 2, 3])
    assert pila.tope() == 3
    assert list(pila) == [3, 2, 1]
    assert repr(pila) == "Pila([1, 2, 3])"


def test_igual_que_list(azar: random.Random) -> None:
    propia: Pila[int] = Pila()
    nativa: list[int] = []
    for _ in range(3000):
        valor = azar.randrange(50)
        if nativa and azar.random() < 0.45:
            assert propia.tope() == nativa[-1]
            assert propia.desapilar() == nativa.pop()
        else:
            propia.apilar(valor)
            nativa.append(valor)
        assert len(propia) == len(nativa)
        assert list(propia) == nativa[::-1]
        assert (valor in propia) == (valor in nativa)
