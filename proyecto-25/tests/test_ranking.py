"""Pruebas del ranking contra valores calculados a mano."""

import pytest

from buscador.indice import Indice, construir_indice
from buscador.ranking import buscar, calcular_idf, peso_tf

# Cuentas a mano, con N = 3:
#   idf(gato)  = ln(4/2) + 1 = 1.693147      (aparece en a)
#   idf(perro) = ln(4/3) + 1 = 1.287682      (aparece en a y b)
#   a: gato = (1 + ln 2) * 1.693147 = 2.866747;  perro = 1.287682
#   |a| = sqrt(2.866747² + 1.287682²) = 3.142668
#   |b| = 1.287682


@pytest.fixture
def indice() -> Indice:
    return construir_indice(
        [("a.txt", "gato gato perro"), ("b.txt", "perro"), ("c.txt", "pez")]
    )


def test_pesos() -> None:
    assert peso_tf(1) == 1
    assert peso_tf(2) == pytest.approx(1.693147, abs=1e-6)
    assert calcular_idf(3, 1) == pytest.approx(1.693147, abs=1e-6)
    assert calcular_idf(3, 3) == 1


def test_normas(indice: Indice) -> None:
    assert indice.normas == pytest.approx([3.142668, 1.287682, 1.693147], abs=1e-6)


def test_consulta_de_un_termino(indice: Indice) -> None:
    resultados = buscar(indice, ["perro"])
    assert [r.documento for r in resultados] == ["b.txt", "a.txt"]
    # b solo habla de perros: coseno 1. Para a: 1.287682 / 3.142668.
    assert [r.puntaje for r in resultados] == pytest.approx([1, 0.409742], abs=1e-6)


def test_consulta_de_dos_terminos(indice: Indice) -> None:
    resultados = buscar(indice, ["gato", "perro"])
    assert [r.documento for r in resultados] == ["a.txt", "b.txt"]
    # |q| = sqrt(1.693147² + 1.287682²) = 2.127175
    # a: (1.693147 * 2.866747 + 1.287682²) / (2.127175 * 3.142668)
    # b: 1.287682 / 2.127175
    assert [r.puntaje for r in resultados] == pytest.approx(
        [0.974113, 0.605348], abs=1e-6
    )


def test_k_limita_y_puede_exceder_los_resultados(indice: Indice) -> None:
    assert len(buscar(indice, ["perro"], k=1)) == 1
    assert len(buscar(indice, ["perro"], k=100)) == 2


@pytest.mark.parametrize("k", [0, -1])
def test_k_invalido(indice: Indice, k: int) -> None:
    with pytest.raises(ValueError):
        buscar(indice, ["perro"], k)


def test_sin_terminos_o_desconocidos(indice: Indice) -> None:
    assert buscar(indice, []) == []
    assert buscar(indice, ["dragon"]) == []
    assert buscar(indice, ["perro", "dragon"]) == buscar(indice, ["perro"])


def test_empates_por_nombre_sin_importar_el_orden_de_carga() -> None:
    indice = construir_indice([("z", "sol"), ("a", "sol"), ("m", "sol")])
    assert [r.documento for r in buscar(indice, ["sol"])] == ["a", "m", "z"]
    assert [r.documento for r in buscar(indice, ["sol"], k=2)] == ["a", "m"]
