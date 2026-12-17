"""Cola (FIFO): el primero en entrar es el primero en salir."""

from collections.abc import Iterable, Iterator
from typing import Generic, TypeVar

from estructuras.lista_enlazada import ListaEnlazada

T = TypeVar("T")


class Cola(Generic[T]):
    """Cola sobre una lista enlazada."""

    def __init__(self, valores: Iterable[T] = ()) -> None:
        """Encola los valores en orden. O(n)."""
        self._datos: ListaEnlazada[T] = ListaEnlazada(valores)

    def encolar(self, valor: T) -> None:
        """Agrega un valor al final. O(1)."""
        self._datos.agregar(valor)

    def desencolar(self) -> T:
        """Quita y devuelve el primero. O(1). IndexError si está vacía."""
        # Con una list nativa, pop(0) sería O(n): mueve todos los demás.
        if not self._datos:
            raise IndexError("la cola está vacía")
        return self._datos.sacar_inicio()

    def frente(self) -> T:
        """Devuelve el primero sin quitarlo. O(1). IndexError si está vacía."""
        if not self._datos:
            raise IndexError("la cola está vacía")
        return self._datos[0]

    def __len__(self) -> int:
        """Cantidad de elementos. O(1)."""
        return len(self._datos)

    def __iter__(self) -> Iterator[T]:
        """Recorre en el orden en que saldrían. O(n)."""
        return iter(self._datos)

    def __contains__(self, valor: object) -> bool:
        """Búsqueda lineal. O(n)."""
        return valor in self._datos

    def __repr__(self) -> str:
        """Representación legible. O(n)."""
        return f"Cola({list(self)!r})"
