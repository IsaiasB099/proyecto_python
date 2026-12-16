"""Punto de entrada del quiz."""

import sys
from pathlib import Path

from quiz import interfaz
from quiz.preguntas import (
    Pregunta,
    PreguntasInvalidasError,
    cargar_preguntas,
    elegir_preguntas,
)
from quiz.puntuacion import (
    Puntaje,
    RankingCorruptoError,
    agregar_al_ranking,
    calcular_resultado,
    cargar_ranking,
    guardar_ranking,
)

# Relativa a este archivo para que funcione desde cualquier carpeta.
CARPETA_DATOS = Path(__file__).parent / "data"
RUTA_PREGUNTAS = CARPETA_DATOS / "preguntas.json"
RUTA_RANKING = CARPETA_DATOS / "ranking.json"


def jugar(preguntas: list[Pregunta]) -> Puntaje:
    """Juega una partida completa y devuelve el puntaje obtenido."""
    nombre = interfaz.pedir_nombre()
    cantidad = interfaz.pedir_cantidad(len(preguntas))
    elegidas = elegir_preguntas(preguntas, cantidad)
    respuestas = [
        interfaz.hacer_pregunta(numero, len(elegidas), pregunta)
        for numero, pregunta in enumerate(elegidas, start=1)
    ]
    resultado = calcular_resultado(elegidas, respuestas)
    interfaz.mostrar_resumen(resultado)
    return Puntaje(nombre, resultado.aciertos, resultado.total)


def actualizar_ranking(puntaje: Puntaje) -> None:
    """Suma el puntaje al ranking, lo guarda y lo muestra."""
    try:
        ranking = agregar_al_ranking(cargar_ranking(RUTA_RANKING), puntaje)
        guardar_ranking(RUTA_RANKING, ranking)
    except RankingCorruptoError as error:
        # No se guarda nada: hacerlo pisaría los puntajes anteriores, que
        # quizás se puedan recuperar a mano.
        interfaz.mostrar_mensaje(f"\nAviso: {error} No se guardó este puntaje.")
        interfaz.mostrar_mensaje(f"Corregilo o borralo: {RUTA_RANKING}")
    except OSError as error:
        interfaz.mostrar_mensaje(f"\nAviso: no se pudo guardar el ranking ({error}).")
    else:
        interfaz.mostrar_ranking(ranking)


def main() -> int:
    """Carga las preguntas y juega. Devuelve el código de salida."""
    try:
        preguntas = cargar_preguntas(RUTA_PREGUNTAS)
    except (PreguntasInvalidasError, OSError) as error:
        interfaz.mostrar_mensaje(f"Error al cargar las preguntas: {error}")
        return 1

    interfaz.mostrar_mensaje("=== Quiz ===")
    try:
        actualizar_ranking(jugar(preguntas))
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C o fin de la entrada: salimos sin mostrar un traceback.
        interfaz.mostrar_mensaje("\nPartida abandonada. ¡Hasta luego!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
