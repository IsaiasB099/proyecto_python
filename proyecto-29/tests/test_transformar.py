"""Pruebas de la transformación."""

import pytest
from sitio import html_autor, html_cita

from etl.transformar import Autor, Cita, transformar_autor, transformar_pagina


def test_cita_limpia() -> None:
    html = html_cita("Hola\n  mundo", "J-K-Rowling", ("vida", "amor"))
    assert transformar_pagina(html) == [
        Cita("Hola mundo", "J-K-Rowling (cita)", "J-K-Rowling", ("amor", "vida"))
    ]


def test_cita_sin_etiquetas() -> None:
    assert transformar_pagina(html_cita("Hola", "x", ()))[0].etiquetas == ()


def test_pagina_pasada_del_final_esta_vacia() -> None:
    assert transformar_pagina("<p>No quotes found!</p>") == []


def test_pagina_irreconocible_es_un_error() -> None:
    with pytest.raises(ValueError, match="reconocibles"):
        transformar_pagina("<p>En mantenimiento</p>")


def test_autor_limpio() -> None:
    assert transformar_autor(html_autor("Albert Einstein"), "Albert-Einstein") == Autor(
        "Albert-Einstein",
        "Albert Einstein",
        "1879-03-14",
        "Ulm, Germany",
        "Físico alemán.",
    )


def test_autor_incompleto_es_un_error() -> None:
    with pytest.raises(ValueError, match="author-born-date"):
        transformar_autor("<h3 class='author-title'>X</h3>", "x")
