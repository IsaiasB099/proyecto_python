"""Operaciones sobre la lista de tareas. No usa input ni print."""

from typing import TypedDict


class Tarea(TypedDict):
    """Forma que tiene cada diccionario de la lista."""

    titulo: str
    completada: bool


def agregar(tareas: list[Tarea], titulo: str) -> Tarea:
    """Agrega una tarea pendiente y la devuelve.

    Lanza ValueError si el título está vacío.
    """
    titulo = titulo.strip()
    if not titulo:
        raise ValueError("El título no puede estar vacío.")
    tarea: Tarea = {"titulo": titulo, "completada": False}
    tareas.append(tarea)
    return tarea


def listar(
    tareas: list[Tarea], completada: bool | None = None
) -> list[tuple[int, Tarea]]:
    """Devuelve pares (número, tarea), filtrados por estado si se indica."""
    # Se numera antes de filtrar: así cada tarea conserva su número en todas las
    # vistas y el que se muestra siempre sirve para completar o eliminar.
    return [
        (numero, tarea)
        for numero, tarea in enumerate(tareas, start=1)
        if completada is None or tarea["completada"] == completada
    ]


def completar(tareas: list[Tarea], numero: int) -> Tarea:
    """Marca una tarea como completada y la devuelve.

    Lanza ValueError si el número no existe.
    """
    tarea = tareas[_indice(tareas, numero)]
    tarea["completada"] = True
    return tarea


def eliminar(tareas: list[Tarea], numero: int) -> Tarea:
    """Quita una tarea de la lista y la devuelve.

    Lanza ValueError si el número no existe.
    """
    return tareas.pop(_indice(tareas, numero))


def _indice(tareas: list[Tarea], numero: int) -> int:
    """Convierte el número que ve el usuario (desde 1) en índice de la lista."""
    # No alcanza con capturar IndexError: los índices negativos son válidos en
    # Python, y con el número 0 se operaría sobre la última tarea.
    if not 1 <= numero <= len(tareas):
        raise ValueError(f"No existe la tarea {numero}.")
    return numero - 1
