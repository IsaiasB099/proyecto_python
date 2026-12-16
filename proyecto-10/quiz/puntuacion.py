"""Cálculo del resultado y manejo del ranking."""

import json
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path

from quiz.preguntas import Pregunta

MAXIMO_RANKING = 5


class RankingCorruptoError(Exception):
    """El archivo existe, pero su contenido no es un ranking válido."""


@dataclass(frozen=True)
class Resultado:
    """Resultado de una partida."""

    total: int
    falladas: tuple[Pregunta, ...]

    @property
    def errores(self) -> int:
        """Cantidad de respuestas incorrectas."""
        return len(self.falladas)

    @property
    def aciertos(self) -> int:
        """Cantidad de respuestas correctas."""
        return self.total - self.errores

    @property
    def porcentaje(self) -> float:
        """Porcentaje de aciertos, de 0 a 100."""
        # Una partida sin preguntas haría dividir por cero.
        return 100 * self.aciertos / self.total if self.total else 0.0


@dataclass(frozen=True)
class Puntaje:
    """Una entrada del ranking."""

    nombre: str
    aciertos: int
    total: int


def calcular_resultado(
    preguntas: Sequence[Pregunta], respuestas: Sequence[int]
) -> Resultado:
    """Compara cada respuesta con la opción correcta de su pregunta."""
    # strict=True avisa si falta o sobra una respuesta; sin eso, zip
    # descartaría las preguntas sobrantes en silencio.
    falladas = tuple(
        pregunta
        for pregunta, respuesta in zip(preguntas, respuestas, strict=True)
        if respuesta != pregunta.correcta
    )
    return Resultado(total=len(preguntas), falladas=falladas)


def agregar_al_ranking(ranking: Sequence[Puntaje], nuevo: Puntaje) -> list[Puntaje]:
    """Devuelve un ranking nuevo con los mejores puntajes, sin tocar el original."""
    # A igual cantidad de aciertos, vale más haberlos logrado en menos
    # preguntas. sorted conserva el orden de los empates, así que el puntaje
    # nuevo, que va al final, queda detrás de los anteriores.
    ordenado = sorted([*ranking, nuevo], key=lambda p: (-p.aciertos, p.total))
    return ordenado[:MAXIMO_RANKING]


def crear_puntaje(datos: object) -> Puntaje:
    """Convierte un elemento del JSON. Lanza ValueError si está mal armado."""
    if not isinstance(datos, dict):
        raise ValueError("tiene que ser un objeto")
    nombre, aciertos, total = (datos.get(c) for c in ("nombre", "aciertos", "total"))
    # Se compara el tipo exacto porque para isinstance un bool también es int.
    if type(nombre) is not str or type(aciertos) is not int or type(total) is not int:
        raise ValueError("faltan datos o tienen otro tipo")
    if not 0 <= aciertos <= total:
        raise ValueError("los aciertos no pueden superar el total")
    return Puntaje(nombre, aciertos, total)


def cargar_ranking(ruta: Path) -> list[Puntaje]:
    """Lee el ranking. Si el archivo todavía no existe, devuelve uno vacío."""
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(datos, list):
            raise ValueError("tiene que ser una lista")
        return [crear_puntaje(elemento) for elemento in datos]
    except FileNotFoundError:
        return []
    except ValueError as error:
        # JSONDecodeError y UnicodeDecodeError son subclases de ValueError.
        raise RankingCorruptoError(f"{ruta.name} está dañado.") from error


def guardar_ranking(ruta: Path, ranking: Sequence[Puntaje]) -> None:
    """Guarda el ranking, reemplazando el anterior."""
    # Se escribe aparte y después se reemplaza: si algo falla a mitad de la
    # escritura, el ranking original queda intacto.
    temporal = ruta.with_name(ruta.name + ".tmp")
    datos = [asdict(puntaje) for puntaje in ranking]
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    temporal.write_text(texto, encoding="utf-8")
    temporal.replace(ruta)
