"""Carga y validación de las reglas extensión → carpeta."""

import json
from pathlib import Path

CARPETA_POR_DEFECTO = "Otros"


class ReglasInvalidasError(Exception):
    """El archivo de reglas no tiene el formato esperado."""


def cargar_reglas(ruta: Path) -> dict[str, str]:
    """Lee el JSON de reglas y devuelve un diccionario extensión → carpeta."""
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ReglasInvalidasError(f"no es un JSON válido ({error})") from error
    return invertir_reglas(datos)


def invertir_reglas(datos: object) -> dict[str, str]:
    """Convierte carpeta → extensiones en extensión → carpeta, validando."""
    if not isinstance(datos, dict):
        raise ReglasInvalidasError("se esperaba un objeto carpeta → extensiones")

    # El archivo agrupa por carpeta porque es más cómodo de editar; acá se
    # invierte para encontrar la carpeta de cada archivo con una sola búsqueda.
    reglas: dict[str, str] = {}
    for carpeta, extensiones in datos.items():
        _validar_carpeta(carpeta)
        if not isinstance(extensiones, list):
            raise ReglasInvalidasError(f"'{carpeta}' debe tener una lista")
        for valor in extensiones:
            extension = _normalizar_extension(valor)
            if extension in reglas:
                raise ReglasInvalidasError(f"la extensión '{extension}' está repetida")
            reglas[extension] = carpeta
    return reglas


def carpeta_para(archivo: Path, reglas: dict[str, str]) -> str:
    """Devuelve el nombre de la carpeta que le corresponde a un archivo."""
    return reglas.get(archivo.suffix.lower(), CARPETA_POR_DEFECTO)


def _validar_carpeta(nombre: str) -> None:
    """Rechaza nombres que no sean una subcarpeta directa."""
    # Algo como "../fotos" o "/tmp" sacaría archivos de la carpeta a ordenar.
    if not nombre.strip() or nombre in {".", ".."} or "/" in nombre or "\\" in nombre:
        raise ReglasInvalidasError(f"nombre de carpeta no válido: '{nombre}'")


def _normalizar_extension(valor: object) -> str:
    """Pasa la extensión a minúsculas y exige el formato '.ext'."""
    if not isinstance(valor, str):
        raise ReglasInvalidasError(f"extensión no válida: {valor!r}")
    extension = valor.strip().lower()
    # Path.suffix solo da la última parte: ".tar.gz" nunca coincidiría.
    if len(extension) < 2 or extension.rfind(".") != 0:
        raise ReglasInvalidasError(
            f"extensión no válida: {valor!r} (usá el formato '.jpg')"
        )
    return extension
