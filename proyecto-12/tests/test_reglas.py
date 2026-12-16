"""Pruebas de la carga y validación de reglas."""

from pathlib import Path

import pytest

from organizador.cli import RUTA_REGLAS
from organizador.reglas import (
    ReglasInvalidasError,
    cargar_reglas,
    carpeta_para,
    invertir_reglas,
)


@pytest.mark.parametrize(
    ("nombre", "carpeta"),
    [
        ("foto.jpg", "Imágenes"),
        ("FOTO.JPG", "Imágenes"),
        ("informe.pdf", "Documentos"),
        ("clip.mp4", "Videos"),
        ("datos.xyz", "Otros"),
        ("sin_extension", "Otros"),
    ],
)
def test_reglas_incluidas(nombre: str, carpeta: str) -> None:
    assert carpeta_para(Path(nombre), cargar_reglas(RUTA_REGLAS)) == carpeta


@pytest.mark.parametrize(
    "datos",
    [
        ["no es un objeto"],
        {"Fotos": ".jpg"},
        {"Fotos": ["jpg"]},
        {"Fotos": [".tar.gz"]},
        {"Fotos": [7]},
        {"Fotos": [".jpg"], "Otras": [".JPG"]},
        {"../fuera": [".jpg"]},
        {"/tmp": [".jpg"]},
        {"..": [".jpg"]},
        {" ": [".jpg"]},
    ],
)
def test_reglas_invalidas(datos: object) -> None:
    with pytest.raises(ReglasInvalidasError):
        invertir_reglas(datos)


def test_json_roto(tmp_path: Path) -> None:
    ruta = tmp_path / "reglas.json"
    ruta.write_text("{roto", encoding="utf-8")
    with pytest.raises(ReglasInvalidasError):
        cargar_reglas(ruta)
