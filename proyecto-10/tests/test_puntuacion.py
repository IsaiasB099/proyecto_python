"""Pruebas del cálculo del resultado y del ranking."""

from pathlib import Path

import pytest

from quiz.preguntas import Pregunta
from quiz.puntuacion import (
    Puntaje,
    RankingCorruptoError,
    agregar_al_ranking,
    calcular_resultado,
    cargar_ranking,
    guardar_ranking,
)

# La opción correcta es 0, 1, 0 y 1, respectivamente.
PREGUNTAS = [Pregunta(f"Pregunta {n}", ("a", "b"), n % 2) for n in range(4)]


@pytest.mark.parametrize(
    ("respuestas", "aciertos", "errores", "porcentaje"),
    [
        ([1, 0, 1, 0], 0, 4, 0),
        ([0, 1, 0, 1], 4, 0, 100),
        ([0, 1, 0, 0], 3, 1, 75),
    ],
    ids=["ninguno", "todos", "algunos"],
)
def test_calcula_el_resultado(
    respuestas: list[int], aciertos: int, errores: int, porcentaje: float
) -> None:
    resultado = calcular_resultado(PREGUNTAS, respuestas)
    assert resultado.aciertos == aciertos
    assert resultado.errores == errores
    assert resultado.porcentaje == porcentaje


def test_informa_las_falladas() -> None:
    assert calcular_resultado(PREGUNTAS, [0, 0, 0, 1]).falladas == (PREGUNTAS[1],)


def test_sin_preguntas_no_divide_por_cero() -> None:
    assert calcular_resultado([], []).porcentaje == 0


def test_rechaza_respuestas_faltantes() -> None:
    with pytest.raises(ValueError):
        calcular_resultado(PREGUNTAS, [0])


def test_ranking_ordena_de_mayor_a_menor() -> None:
    ranking = [Puntaje("Ana", 5, 10), Puntaje("Beto", 2, 10)]
    nombres = [p.nombre for p in agregar_al_ranking(ranking, Puntaje("Caro", 3, 10))]
    assert nombres == ["Ana", "Caro", "Beto"]


def test_ranking_desempata_por_menos_preguntas_y_antiguedad() -> None:
    ranking = [Puntaje("Ana", 5, 10)]
    ranking = agregar_al_ranking(ranking, Puntaje("Beto", 5, 10))
    ranking = agregar_al_ranking(ranking, Puntaje("Caro", 5, 6))
    assert [p.nombre for p in ranking] == ["Caro", "Ana", "Beto"]


def test_ranking_conserva_cinco_y_no_modifica_el_original() -> None:
    original = [Puntaje(f"J{n}", n, 10) for n in (9, 8, 7, 6, 5)]
    copia = list(original)
    nuevo = agregar_al_ranking(original, Puntaje("Nueva", 10, 10))
    assert [p.aciertos for p in nuevo] == [10, 9, 8, 7, 6]
    assert original == copia


def test_guardar_y_cargar_devuelve_lo_mismo(tmp_path: Path) -> None:
    ruta = tmp_path / "ranking.json"
    ranking = [Puntaje("Íñigo", 4, 5), Puntaje("Ana", 1, 5)]
    guardar_ranking(ruta, ranking)
    assert cargar_ranking(ruta) == ranking


def test_sin_archivo_el_ranking_esta_vacio(tmp_path: Path) -> None:
    assert cargar_ranking(tmp_path / "ranking.json") == []


@pytest.mark.parametrize(
    "texto",
    ["", "{}", '[{"nombre": "Ana"}]', '[{"nombre": "Ana", "aciertos": 9, "total": 5}]'],
)
def test_detecta_un_ranking_danado(tmp_path: Path, texto: str) -> None:
    ruta = tmp_path / "ranking.json"
    ruta.write_text(texto, encoding="utf-8")
    with pytest.raises(RankingCorruptoError):
        cargar_ranking(ruta)
