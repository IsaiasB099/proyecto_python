"""Pruebas de la carga y selección de preguntas."""

import json
import random
from pathlib import Path

import pytest

from quiz.preguntas import (
    Pregunta,
    PreguntasInvalidasError,
    cargar_preguntas,
    elegir_preguntas,
)

RUTA_REAL = Path(__file__).parent.parent / "data" / "preguntas.json"
MULTIPLE = {
    "tipo": "multiple",
    "enunciado": "¿2 + 2?",
    "opciones": ["3", "4"],
    "correcta": "4",
}
VERDADERO_FALSO = {
    "tipo": "verdadero_falso",
    "enunciado": "El cielo es verde.",
    "correcta": False,
}


@pytest.fixture
def preguntas() -> list[Pregunta]:
    """Diez preguntas distintas."""
    return [Pregunta(f"Pregunta {n}", ("a", "b"), 0) for n in range(10)]


def escribir(carpeta: Path, datos: object) -> Path:
    """Guarda los datos como JSON y devuelve la ruta."""
    ruta = carpeta / "preguntas.json"
    ruta.write_text(json.dumps(datos), encoding="utf-8")
    return ruta


def test_carga_los_dos_tipos(tmp_path: Path) -> None:
    assert cargar_preguntas(escribir(tmp_path, [MULTIPLE, VERDADERO_FALSO])) == [
        Pregunta("¿2 + 2?", ("3", "4"), 1),
        Pregunta("El cielo es verde.", ("Verdadero", "Falso"), 1),
    ]


def test_el_archivo_del_proyecto_es_valido() -> None:
    assert cargar_preguntas(RUTA_REAL)


@pytest.mark.parametrize(
    "cambio",
    [
        {"correcta": "5"},
        {"opciones": ["4"]},
        {"opciones": ["4", "4"]},
        {"enunciado": " "},
        {"tipo": "otro"},
    ],
)
def test_el_error_indica_que_pregunta_esta_mal(tmp_path: Path, cambio: dict) -> None:
    ruta = escribir(tmp_path, [VERDADERO_FALSO, MULTIPLE | cambio])
    with pytest.raises(PreguntasInvalidasError, match="pregunta 2"):
        cargar_preguntas(ruta)


def test_rechaza_enunciados_repetidos(tmp_path: Path) -> None:
    with pytest.raises(PreguntasInvalidasError, match="repetido"):
        cargar_preguntas(escribir(tmp_path, [MULTIPLE, MULTIPLE]))


def test_rechaza_un_json_mal_escrito(tmp_path: Path) -> None:
    ruta = tmp_path / "preguntas.json"
    ruta.write_text("[{", encoding="utf-8")
    with pytest.raises(PreguntasInvalidasError):
        cargar_preguntas(ruta)


def test_elige_la_cantidad_pedida_sin_repetir(preguntas: list[Pregunta]) -> None:
    # Varias semillas, para no depender de un único sorteo favorable.
    for semilla in range(50):
        elegidas = elegir_preguntas(preguntas, 8, random.Random(semilla))
        assert len(elegidas) == 8
        assert len(set(elegidas)) == 8


def test_si_no_alcanzan_devuelve_todas(preguntas: list[Pregunta]) -> None:
    elegidas = elegir_preguntas(preguntas, 50)
    assert len(elegidas) == 10
    assert set(elegidas) == set(preguntas)


def test_rechaza_cantidad_menor_a_uno(preguntas: list[Pregunta]) -> None:
    with pytest.raises(ValueError):
        elegir_preguntas(preguntas, 0)
