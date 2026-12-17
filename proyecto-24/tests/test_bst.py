"""Pruebas de ArbolBinarioBusqueda contra set y sorted."""

import random

import pytest

from estructuras import ArbolBinarioBusqueda


def test_vacio() -> None:
    arbol: ArbolBinarioBusqueda[int] = ArbolBinarioBusqueda()
    assert len(arbol) == 0
    assert list(arbol) == []
    assert 1 not in arbol
    assert arbol.altura() == 0
    with pytest.raises(ValueError):
        arbol.minimo()
    with pytest.raises(ValueError):
        arbol.maximo()
    with pytest.raises(KeyError):
        arbol.eliminar(1)


def test_ignora_duplicados() -> None:
    arbol = ArbolBinarioBusqueda([2, 1])
    assert arbol.insertar(3) is True
    assert arbol.insertar(2) is False
    assert len(arbol) == 3
    assert repr(arbol) == "ArbolBinarioBusqueda([1, 2, 3])"


@pytest.mark.parametrize("valor", [10, 20, 30, 50, 60, 70, 80])
def test_eliminar_segun_cantidad_de_hijos(valor: int) -> None:
    """Cubre hojas, nodos con un hijo, con dos hijos y la raíz."""
    valores = [50, 20, 70, 10, 30, 60, 80, 65]
    arbol = ArbolBinarioBusqueda(valores)
    arbol.eliminar(valor)
    assert list(arbol) == sorted(set(valores) - {valor})


def test_datos_ordenados_degradan_sin_fallar() -> None:
    """Con 5000 niveles, una versión recursiva daría RecursionError."""
    n = 5000
    arbol = ArbolBinarioBusqueda(range(n))
    assert arbol.altura() == n
    assert list(arbol) == list(range(n))
    assert n - 1 in arbol
    arbol.eliminar(n - 1)
    assert arbol.maximo() == n - 2


def test_datos_aleatorios_dan_poca_altura(azar: random.Random) -> None:
    n = 5000
    arbol = ArbolBinarioBusqueda(azar.sample(range(n), n))
    assert arbol.altura() < 50


def test_igual_que_set(azar: random.Random) -> None:
    propio: ArbolBinarioBusqueda[int] = ArbolBinarioBusqueda()
    nativo: set[int] = set()
    for _ in range(3000):
        valor = azar.randrange(100)
        if azar.random() < 0.5:
            assert propio.insertar(valor) == (valor not in nativo)
            nativo.add(valor)
        elif valor in nativo:
            propio.eliminar(valor)
            nativo.remove(valor)
        else:
            with pytest.raises(KeyError):
                propio.eliminar(valor)

        otro = azar.randrange(100)
        assert (otro in propio) == (otro in nativo)
        assert len(propio) == len(nativo)
        assert list(propio) == sorted(nativo)
        if nativo:
            assert propio.minimo() == min(nativo)
            assert propio.maximo() == max(nativo)
