"""Operaciones aritméticas básicas.

Este módulo no usa input ni print: solo calcula. Así se puede reutilizar
y probar sin depender de la consola.
"""

from collections.abc import Callable


def sumar(a: float, b: float) -> float:
    """Devuelve a + b."""
    return a + b


def restar(a: float, b: float) -> float:
    """Devuelve a - b."""
    return a - b


def multiplicar(a: float, b: float) -> float:
    """Devuelve a * b."""
    return a * b


def dividir(a: float, b: float) -> float:
    """Devuelve a / b.

    Si b es 0, Python lanza ZeroDivisionError. No lo atrapamos acá porque
    decidir cómo avisarle al usuario es tarea de la interfaz (main.py).
    """
    return a / b


# Un diccionario símbolo -> función evita una larga cadena de if/elif
# y hace que agregar una operación nueva sea una sola línea.
OPERACIONES: dict[str, Callable[[float, float], float]] = {
    "+": sumar,
    "-": restar,
    "*": multiplicar,
    "/": dividir,
}
