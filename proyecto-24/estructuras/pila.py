"""Pila (LIFO): el último en entrar es el primero en salir."""

from collections.abc import Iterable, Iterator
from typing import Generic, TypeVar

from estructuras.lista_enlazada import ListaEnlazada

T = TypeVar("T")


class Pila(Generic[T]):
    """Pila sobre una lista enlazada."""

    def __init__(self, valores: Iterable[T] = ()) -> None:
        """Apila los valores en orden: el último queda en el tope. O(n)."""
        # Se compone en vez de heredar: así no se puede insertar en el medio.
        self._datos: ListaEnlazada[T] = ListaEnlazada()
        for valor in valores:
            self.apilar(valor)

    def apilar(self, valor: T) -> None:
        """Pone un valor en el tope. O(1)."""
        # El tope es la cabeza: sacar de la cola sería O(n), porque un nodo
        # simple no conoce a su anterior.
        self._datos.agregar_inicio(valor)

    def desapilar(self) -> T:
        """Quita y devuelve el tope. O(1). IndexError si está vacía."""
        if not self._datos:
            raise IndexError("la pila está vacía")
        return self._datos.sacar_inicio()

    def tope(self) -> T:
        """Devuelve el tope sin quitarlo. O(1). IndexError si está vacía."""
        if not self._datos:
            raise IndexError("la pila está vacía")
        return self._datos[0]

    def __len__(self) -> int:
        """Cantidad de elementos. O(1)."""
        return len(self._datos)

    def __iter__(self) -> Iterator[T]:
        """Recorre desde el tope, en el orden en que saldrían. O(n)."""
        return iter(self._datos)

    def __contains__(self, valor: object) -> bool:
        """Búsqueda lineal. O(n)."""
        return valor in self._datos

    def __repr__(self) -> str:
        """Representación legible, en orden de apilado. O(n)."""
        return f"Pila({list(self)[::-1]!r})"
