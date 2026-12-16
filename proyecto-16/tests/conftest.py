"""Datos chicos y conocidos, para poder calcular a mano cada resultado."""

import pandas as pd
import pytest

from src.limpieza import limpiar


def fila(show_id: str, **cambios: object) -> dict[str, object]:
    """Arma una fila válida con los cambios pedidos."""
    base = {
        "show_id": show_id,
        "type": "Movie",
        "title": f"Título {show_id}",
        "director": "Ana",
        "cast": "Beto",
        "country": "Paraguay",
        "date_added": "May 1, 2019",
        "release_year": 2019,
        "rating": "PG",
        "duration": "90 min",
        "listed_in": "Dramas",
        "description": "Sinopsis",
    }
    return base | cambios


@pytest.fixture
def crudo() -> pd.DataFrame:
    """Catálogo sucio: un duplicado, espacios, nulos y una fecha imposible."""
    return pd.DataFrame(
        [
            fila("s1", title="Repetida"),
            fila("s2", title="Repetida "),
            fila("s3", date_added=" June 2, 2018", release_year=2000, duration="120 min",
                 country="Paraguay, Brazil,", listed_in="Dramas, Comedies"),
            fila("s4", director=None, country=None, date_added=None, release_year=2005),
            fila("s5", release_year=2020),
            fila("s6", type="TV Show", duration="1 Season", listed_in="TV Dramas"),
            fila("s7", type="TV Show", duration="3 Seasons", country="Brazil",
                 listed_in="TV Dramas", date_added="January 5, 2020"),
        ]
    )


@pytest.fixture
def limpio(crudo: pd.DataFrame) -> pd.DataFrame:
    """El mismo catálogo ya limpio."""
    return limpiar(crudo)
