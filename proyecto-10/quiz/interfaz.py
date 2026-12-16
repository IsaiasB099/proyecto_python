"""Entrada y salida por consola: el único módulo con input y print."""

from collections.abc import Sequence

from quiz.preguntas import Pregunta
from quiz.puntuacion import Puntaje, Resultado


def mostrar_mensaje(texto: str) -> None:
    """Muestra un aviso."""
    print(texto)


def pedir_nombre() -> str:
    """Pide el nombre hasta que no esté vacío."""
    while True:
        nombre = " ".join(input("Tu nombre: ").split())
        if nombre:
            return nombre
        print("Error: el nombre no puede estar vacío.")


def pedir_numero(mensaje: str, maximo: int | None = None) -> int:
    """Pide un entero desde 1, hasta `maximo` si se indica."""
    while True:
        try:
            numero = int(input(mensaje))
        except ValueError:
            print("Error: escribí un número entero.")
            continue
        if numero < 1:
            print("Error: el número tiene que ser 1 o más.")
        elif maximo is not None and numero > maximo:
            print(f"Error: elegí un número del 1 al {maximo}.")
        else:
            return numero


def pedir_cantidad(disponibles: int) -> int:
    """Pide cuántas preguntas responder."""
    cantidad = pedir_numero(f"¿Cuántas preguntas? (hay {disponibles}): ")
    if cantidad > disponibles:
        print(f"Solo hay {disponibles}: vas a responder todas.")
    return cantidad


def hacer_pregunta(numero: int, total: int, pregunta: Pregunta) -> int:
    """Muestra una pregunta y devuelve la posición de la opción elegida."""
    print(f"\nPregunta {numero} de {total}: {pregunta.enunciado}")
    for posicion, opcion in enumerate(pregunta.opciones, start=1):
        print(f"  {posicion}. {opcion}")
    # En pantalla se cuenta desde 1, pero las posiciones empiezan en 0.
    respuesta = pedir_numero("Respuesta: ", len(pregunta.opciones)) - 1
    if respuesta == pregunta.correcta:
        print("¡Correcto!")
    else:
        print(f"Incorrecto. Era: {pregunta.opciones[pregunta.correcta]}")
    return respuesta


def mostrar_resumen(resultado: Resultado) -> None:
    """Muestra aciertos, errores y las preguntas falladas."""
    print("\n=== Resumen ===")
    print(f"Aciertos: {resultado.aciertos} de {resultado.total}")
    print(f"Errores:  {resultado.errores}")
    print(f"Puntaje:  {resultado.porcentaje:.0f}%")
    if resultado.falladas:
        print("\nPara repasar:")
    for pregunta in resultado.falladas:
        print(f"- {pregunta.enunciado}")
        print(f"    Respuesta: {pregunta.opciones[pregunta.correcta]}")


def mostrar_ranking(ranking: Sequence[Puntaje]) -> None:
    """Muestra los mejores puntajes."""
    print("\n=== Ranking ===")
    for puesto, puntaje in enumerate(ranking, start=1):
        print(f"{puesto}. {puntaje.nombre}: {puntaje.aciertos} de {puntaje.total}")
