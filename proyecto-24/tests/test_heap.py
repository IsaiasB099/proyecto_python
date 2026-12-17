"""Pruebas de Heap contra heapq."""

import heapq
import random

import pytest

from estructuras import Heap


def test_vacio() -> None:
    heap: Heap[int] = Heap()
    assert len(heap) == 0
    assert list(heap) == []
    assert 1 not in heap
    with pytest.raises(IndexError):
        heap.extraer_minimo()
    with pytest.raises(IndexError):
        heap.minimo()


def test_un_elemento() -> None:
    heap = Heap([4])
    assert repr(heap) == "Heap([4])"
    assert heap.extraer_minimo() == 4
    assert len(heap) == 0


def test_no_modifica_la_lista_original() -> None:
    original = [3, 2, 1]
    Heap(original)
    assert original == [3, 2, 1]


@pytest.mark.parametrize("largo", [0, 1, 2, 3, 10, 999])
def test_extraer_todo_ordena(azar: random.Random, largo: int) -> None:
    valores = [azar.randrange(100) for _ in range(largo)]
    heap = Heap(valores)
    assert [heap.extraer_minimo() for _ in valores] == sorted(valores)


def test_igual_que_heapq(azar: random.Random) -> None:
    propio: Heap[int] = Heap()
    nativo: list[int] = []
    for _ in range(3000):
        valor = azar.randrange(100)
        if nativo and azar.random() < 0.45:
            assert propio.extraer_minimo() == heapq.heappop(nativo)
        else:
            propio.insertar(valor)
            heapq.heappush(nativo, valor)
        assert len(propio) == len(nativo)
        # El orden interno puede diferir: se comparan los contenidos.
        assert sorted(propio) == sorted(nativo)
        assert (valor in propio) == (valor in nativo)
        if nativo:
            assert propio.minimo() == nativo[0]
