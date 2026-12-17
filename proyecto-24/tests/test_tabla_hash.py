"""Pruebas de TablaHash contra dict."""

import random

import pytest

from estructuras import TablaHash


class ClaveQueColisiona:
    """Clave con hash constante: todas caen en la misma cubeta."""

    def __init__(self, numero: int) -> None:
        self.numero = numero

    def __hash__(self) -> int:
        return 7

    def __eq__(self, otro: object) -> bool:
        return isinstance(otro, ClaveQueColisiona) and self.numero == otro.numero


def test_vacia() -> None:
    tabla: TablaHash[str, int] = TablaHash()
    assert len(tabla) == 0
    assert list(tabla) == []
    assert list(tabla.items()) == []
    assert "a" not in tabla
    assert tabla.obtener("a") is None
    assert tabla.obtener("a", 5) == 5
    with pytest.raises(KeyError):
        tabla["a"]
    with pytest.raises(KeyError):
        del tabla["a"]


def test_reemplazar_no_duplica() -> None:
    tabla = TablaHash([("a", 1), ("a", 2)])
    assert len(tabla) == 1
    assert tabla["a"] == 2
    assert repr(tabla) == "TablaHash([('a', 2)])"


def test_clave_no_hasheable() -> None:
    tabla: TablaHash = TablaHash()
    with pytest.raises(TypeError):
        tabla[[1]] = 1


@pytest.mark.parametrize("borrada", range(20))
def test_colisiones(borrada: int) -> None:
    """Borrar al inicio, medio o final de una cadena no pierde las demás."""
    tabla = TablaHash((ClaveQueColisiona(n), n) for n in range(20))
    del tabla[ClaveQueColisiona(borrada)]
    assert ClaveQueColisiona(borrada) not in tabla
    assert len(tabla) == 19
    assert all(
        tabla[ClaveQueColisiona(n)] == n for n in range(20) if n != borrada
    )


def test_igual_que_dict(azar: random.Random) -> None:
    propia: TablaHash[int | str, int] = TablaHash()
    nativa: dict[int | str, int] = {}
    for paso in range(5000):
        numero = azar.randint(-200, 200)
        clave: int | str = numero if azar.random() < 0.5 else str(numero)
        if azar.random() < 0.65:
            propia[clave] = paso
            nativa[clave] = paso
        elif clave in nativa:
            del propia[clave]
            del nativa[clave]
        else:
            with pytest.raises(KeyError):
                del propia[clave]

        assert (clave in propia) == (clave in nativa)
        assert propia.obtener(clave) == nativa.get(clave)
        assert len(propia) == len(nativa)
        # El largo se compara aparte porque dict() ocultaría repetidos.
        pares = list(propia.items())
        assert len(pares) == len(nativa)
        assert dict(pares) == nativa
    assert set(propia) == set(nativa)
