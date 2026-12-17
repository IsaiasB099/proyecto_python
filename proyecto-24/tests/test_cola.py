"""Pruebas de Cola contra collections.deque."""

import random
from collections import deque

import pytest

from estructuras import Cola


def test_vacia() -> None:
    cola: Cola[int] = Cola()
    assert len(cola) == 0
    assert list(cola) == []
    assert 1 not in cola
    with pytest.raises(IndexError, match="cola"):
        cola.desencolar()
    with pytest.raises(IndexError, match="cola"):
        cola.frente()


def test_orden_y_repr() -> None:
    cola = Cola([1, 2, 3])
    assert cola.frente() == 1
    assert list(cola) == [1, 2, 3]
    assert repr(cola) == "Cola([1, 2, 3])"


def test_igual_que_deque(azar: random.Random) -> None:
    propia: Cola[int] = Cola()
    nativa: deque[int] = deque()
    for _ in range(3000):
        valor = azar.randrange(50)
        if nativa and azar.random() < 0.45:
            assert propia.frente() == nativa[0]
            assert propia.desencolar() == nativa.popleft()
        else:
            propia.encolar(valor)
            nativa.append(valor)
        assert len(propia) == len(nativa)
        assert list(propia) == list(nativa)
        assert (valor in propia) == (valor in nativa)
