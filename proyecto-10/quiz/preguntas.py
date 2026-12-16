"""Carga, validación y selección de las preguntas."""

import json
import random
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path


class PreguntasInvalidasError(Exception):
    """El archivo de preguntas no tiene el formato esperado."""


@dataclass(frozen=True)
class Pregunta:
    """Una pregunta con sus opciones y la posición de la correcta."""

    enunciado: str
    opciones: tuple[str, ...]
    correcta: int


def crear_pregunta(datos: object) -> Pregunta:
    """Convierte un elemento del JSON. Lanza ValueError si está mal armado."""
    if not isinstance(datos, dict):
        raise ValueError("tiene que ser un objeto")
    enunciado = datos.get("enunciado")
    if not isinstance(enunciado, str) or not enunciado.strip():
        raise ValueError("falta el enunciado")
    correcta = datos.get("correcta")

    if datos.get("tipo") == "verdadero_falso":
        if not isinstance(correcta, bool):
            raise ValueError("'correcta' tiene que ser true o false")
        # Se guarda como una de dos opciones: así el resto del programa no
        # necesita distinguir entre tipos de pregunta.
        return Pregunta(enunciado, ("Verdadero", "Falso"), 0 if correcta else 1)

    if datos.get("tipo") == "multiple":
        opciones = datos.get("opciones")
        if (
            not isinstance(opciones, list)
            or len(opciones) < 2
            or not all(isinstance(opcion, str) for opcion in opciones)
        ):
            raise ValueError("'opciones' tiene que ser una lista de 2 o más textos")
        if len(set(opciones)) != len(opciones):
            raise ValueError("hay opciones repetidas")
        if correcta not in opciones:
            raise ValueError("'correcta' no coincide con ninguna opción")
        return Pregunta(enunciado, tuple(opciones), opciones.index(correcta))

    raise ValueError("'tipo' tiene que ser 'multiple' o 'verdadero_falso'")


def cargar_preguntas(ruta: Path) -> list[Pregunta]:
    """Lee las preguntas. Lanza PreguntasInvalidasError si algo está mal."""
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        raise PreguntasInvalidasError(f"{ruta.name} no es un JSON válido.") from error
    if not isinstance(datos, list) or not datos:
        raise PreguntasInvalidasError(f"{ruta.name} tiene que ser una lista no vacía.")

    preguntas: list[Pregunta] = []
    vistos: set[str] = set()
    for numero, elemento in enumerate(datos, start=1):
        try:
            pregunta = crear_pregunta(elemento)
            # random.sample no repite posiciones, pero sí repetiría una
            # pregunta que esté escrita dos veces en el archivo.
            if pregunta.enunciado in vistos:
                raise ValueError("el enunciado está repetido")
        except ValueError as error:
            raise PreguntasInvalidasError(
                f"{ruta.name}, pregunta {numero}: {error}."
            ) from error
        vistos.add(pregunta.enunciado)
        preguntas.append(pregunta)
    return preguntas


def elegir_preguntas(
    preguntas: Sequence[Pregunta],
    cantidad: int,
    generador: random.Random | None = None,
) -> list[Pregunta]:
    """Elige preguntas al azar sin repetir; si no alcanzan, devuelve todas."""
    if cantidad < 1:
        raise ValueError("La cantidad tiene que ser al menos 1.")
    # Recibir el generador permite que las pruebas usen una semilla fija.
    generador = generador or random.Random()
    # sample falla si se le piden más elementos de los que hay.
    return generador.sample(preguntas, min(cantidad, len(preguntas)))
