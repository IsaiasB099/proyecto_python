"""Pruebas de ListaEnlazada contra list."""

import random

import pytest

from estructuras import ListaEnlazada


def test_vacia() -> None:
    lista: ListaEnlazada[int] = ListaEnlazada()
    assert len(lista) == 0
    assert list(lista) == []
    assert 1 not in lista
    with pytest.raises(IndexError):
        lista[0]
    with pytest.raises(IndexError):
        lista.sacar_inicio()
    with pytest.raises(ValueError):
        lista.eliminar(1)


@pytest.mark.parametrize("indice", [-4, 3])
def test_indice_fuera_de_rango(indice: int) -> None:
    lista = ListaEnlazada([1, 2, 3])
    with pytest.raises(IndexError):
        lista[indice]
    with pytest.raises(IndexError):
        lista[indice] = 0


def test_agregar_despues_de_eliminar_el_ultimo() -> None:
    """Falla si el puntero a la cola queda apuntando al nodo eliminado."""
    lista = ListaEnlazada([1, 2])
    lista.eliminar(2)
    lista.agregar(3)
    assert list(lista) == [1, 3]


def test_reutilizar_despues_de_vaciar() -> None:
    lista = ListaEnlazada([1])
    lista.sacar_inicio()
    lista.agregar(2)
    assert list(lista) == [2]


def test_repr() -> None:
    assert repr(ListaEnlazada([1, 2])) == "ListaEnlazada([1, 2])"


def test_igual_que_list(azar: random.Random) -> None:
    propia: ListaEnlazada[int] = ListaEnlazada()
    nativa: list[int] = []
    for _ in range(3000):
        valor = azar.randrange(30)
        # Rango más amplio que la lista para cubrir negativos y excedidos.
        indice = azar.randint(-len(nativa) - 2, len(nativa) + 2)
        operacion = azar.choice(
            ["agregar", "inicio", "insertar", "eliminar", "sacar", "asignar"]
        )
        if operacion == "agregar":
            propia.agregar(valor)
            nativa.append(valor)
        elif operacion == "inicio":
            propia.agregar_inicio(valor)
            nativa.insert(0, valor)
        elif operacion == "insertar":
            propia.insertar(indice, valor)
            nativa.insert(indice, valor)
        elif operacion == "eliminar" and valor in nativa:
            propia.eliminar(valor)
            nativa.remove(valor)
        elif operacion == "sacar" and nativa:
            assert propia.sacar_inicio() == nativa.pop(0)
        elif operacion == "asignar" and -len(nativa) <= indice < len(nativa):
            propia[indice] = valor
            nativa[indice] = valor
            assert propia[indice] == nativa[indice]

        assert len(propia) == len(nativa)
        assert list(propia) == nativa
        assert (valor in propia) == (valor in nativa)
