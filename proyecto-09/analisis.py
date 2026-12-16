"""Lógica del analizador: limpieza, conteo y estadísticas de un texto."""

import string
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

# string.punctuation solo trae los signos del inglés.
SIGNOS = string.punctuation + "¿¡«»“”‘’„…—–·ºª°"

# Pueden unir dos palabras sin espacios: "dijo—respondió" o "bueno...pero".
# El guion simple no está porque forma palabras como "teórico-práctico".
SEPARADORES = ("—", "–", "--", "…", "...")


@dataclass(frozen=True)
class Resultado:
    """Estadísticas de un texto."""

    lineas: int
    palabras: int
    unicas: int
    longitud_media: float
    frecuencias: Counter[str]


def limpiar_palabra(texto: str) -> str:
    """Pasa a minúsculas y quita los signos de los bordes."""
    # strip no toca el interior, así que conserva guiones y apóstrofos.
    return texto.strip(SIGNOS).lower()


def extraer_palabras(linea: str) -> list[str]:
    """Devuelve las palabras de una línea, ya limpias."""
    for separador in SEPARADORES:
        linea = linea.replace(separador, " ")
    limpias = (limpiar_palabra(trozo) for trozo in linea.split())
    # Un signo suelto queda vacío al limpiarlo y no es una palabra.
    return [palabra for palabra in limpias if palabra]


def contar_a_mano(palabras: Iterable[str]) -> dict[str, int]:
    """Cuenta repeticiones con un diccionario común.

    El programa no la usa: muestra qué hace Counter por dentro.
    """
    conteo: dict[str, int] = {}
    for palabra in palabras:
        # get evita el KeyError la primera vez que aparece cada palabra.
        conteo[palabra] = conteo.get(palabra, 0) + 1
    return conteo


def analizar(lineas: Iterable[str]) -> Resultado:
    """Calcula las estadísticas recorriendo el texto una sola vez."""
    # Recibe líneas y no una ruta: sirve tanto un archivo abierto, que se lee
    # de a una línea sin cargarlo entero, como una lista para probar.
    frecuencias: Counter[str] = Counter()
    total_lineas = 0
    for linea in lineas:
        total_lineas += 1
        frecuencias.update(extraer_palabras(linea))

    total = sum(frecuencias.values())
    letras = sum(len(palabra) * veces for palabra, veces in frecuencias.items())
    return Resultado(
        lineas=total_lineas,
        palabras=total,
        unicas=len(frecuencias),
        # Un texto sin palabras haría dividir por cero.
        longitud_media=letras / total if total else 0.0,
        frecuencias=frecuencias,
    )


def mas_frecuentes(
    frecuencias: Mapping[str, int], stopwords: set[str], cantidad: int = 10
) -> list[tuple[str, int]]:
    """Devuelve las palabras más repetidas, de mayor a menor, sin stopwords."""
    candidatas = [par for par in frecuencias.items() if par[0] not in stopwords]
    # El signo menos ordena las cantidades de mayor a menor y deja los empates
    # en orden alfabético; con reverse=True se invertirían los dos criterios.
    return sorted(candidatas, key=lambda par: (-par[1], par[0]))[:cantidad]


def cargar_stopwords(ruta: Path) -> set[str]:
    """Lee las stopwords del archivo, separadas por espacios o renglones."""
    # Un set porque se consulta una vez por cada palabra única del texto.
    return set(ruta.read_text(encoding="utf-8").split())
