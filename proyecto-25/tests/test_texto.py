"""Pruebas de la normalización de texto."""

import unicodedata

import pytest

from buscador.texto import STOPWORDS, extraer_terminos, normalizar, tokenizar


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("CANCIÓN", "cancion"),
        ("pingüino", "pinguino"),
        ("Año", "año"),
        ("São", "sao"),
        ("", ""),
    ],
)
def test_normalizar(entrada: str, esperado: str) -> None:
    assert normalizar(entrada) == esperado


def test_normalizar_no_depende_de_la_forma_unicode() -> None:
    # La misma ñ puede venir como un carácter o como n + virgulilla.
    assert normalizar(unicodedata.normalize("NFD", "Ñandú")) == "ñandu"


def test_tokenizar_separa_por_puntuacion_y_guion_bajo() -> None:
    assert list(tokenizar("hola, mundo_cruel (64)...")) == [
        "hola", "mundo", "cruel", "64",
    ]


def test_extraer_terminos_quita_stopwords_y_conserva_repetidos() -> None:
    assert list(extraer_terminos("El gato y EL gato, también el perro")) == [
        "gato", "gato", "perro",
    ]


def test_extraer_terminos_es_perezoso() -> None:
    terminos = extraer_terminos("gato perro")
    assert next(terminos) == "gato"
    assert list(terminos) == ["perro"]


def test_stopwords_ya_estan_normalizadas() -> None:
    # Una stopword con tilde no coincidiría nunca con un token normalizado.
    assert all(normalizar(palabra) == palabra for palabra in STOPWORDS)
