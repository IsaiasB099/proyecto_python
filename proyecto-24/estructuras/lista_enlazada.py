"""Lista enlazada simple, con punteros a la cabeza y a la cola."""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Generic, TypeVar

T = TypeVar("T")


class _Nodo(Generic[T]):
    """Un valor y la referencia al nodo que le sigue."""

    # Sin __slots__ cada nodo cargaría un diccionario propio: mucha memoria
    # para guardar solo dos referencias.
    __slots__ = ("valor", "siguiente")

    def __init__(self, valor: T, siguiente: _Nodo[T] | None = None) -> None:
        self.valor = valor
        self.siguiente = siguiente


class ListaEnlazada(Generic[T]):
    """Secuencia de nodos: rápida en los extremos, lenta en el medio."""

    def __init__(self, valores: Iterable[T] = ()) -> None:
        """Crea la lista a partir de un iterable. O(n)."""
        self._cabeza: _Nodo[T] | None = None
        self._cola: _Nodo[T] | None = None
        # Guardar el largo evita recorrer todos los nodos en cada len().
        self._largo = 0
        for valor in valores:
            self.agregar(valor)

    def agregar(self, valor: T) -> None:
        """Agrega al final. O(1) gracias al puntero a la cola."""
        nodo = _Nodo(valor)
        if self._cola is None:
            self._cabeza = nodo
        else:
            self._cola.siguiente = nodo
        self._cola = nodo
        self._largo += 1

    def agregar_inicio(self, valor: T) -> None:
        """Agrega al principio. O(1)."""
        self._cabeza = _Nodo(valor, self._cabeza)
        if self._cola is None:
            self._cola = self._cabeza
        self._largo += 1

    def insertar(self, indice: int, valor: T) -> None:
        """Inserta antes del índice; fuera de rango usa el extremo. O(n)."""
        if indice < 0:
            indice += self._largo
        if indice <= 0:
            self.agregar_inicio(valor)
        elif indice >= self._largo:
            self.agregar(valor)
        else:
            anterior = self._nodo_en(indice - 1)
            anterior.siguiente = _Nodo(valor, anterior.siguiente)
            self._largo += 1

    def sacar_inicio(self) -> T:
        """Quita y devuelve el primero. O(1). IndexError si está vacía."""
        if self._cabeza is None:
            raise IndexError("la lista está vacía")
        valor = self._cabeza.valor
        self._desenganchar(None, self._cabeza)
        return valor

    def eliminar(self, valor: T) -> None:
        """Quita la primera aparición. O(n). ValueError si no está."""
        anterior: _Nodo[T] | None = None
        actual = self._cabeza
        while actual is not None:
            if actual.valor is valor or actual.valor == valor:
                self._desenganchar(anterior, actual)
                return
            anterior, actual = actual, actual.siguiente
        raise ValueError(f"{valor!r} no está en la lista")

    def _desenganchar(self, anterior: _Nodo[T] | None, nodo: _Nodo[T]) -> None:
        """Saca un nodo de la cadena conociendo el anterior. O(1)."""
        if anterior is None:
            self._cabeza = nodo.siguiente
        else:
            anterior.siguiente = nodo.siguiente
        # Si era el último, la cola apuntaría a un nodo que ya no está.
        if nodo is self._cola:
            self._cola = anterior
        self._largo -= 1

    def _nodo_en(self, indice: int) -> _Nodo[T]:
        """Busca el nodo de una posición; acepta negativos. O(n)."""
        if indice < 0:
            indice += self._largo
        if not 0 <= indice < self._largo:
            raise IndexError("índice fuera de rango")
        nodo = self._cabeza
        for _ in range(indice):
            assert nodo is not None
            nodo = nodo.siguiente
        assert nodo is not None
        return nodo

    def __getitem__(self, indice: int) -> T:
        """Devuelve el valor de una posición. O(n)."""
        return self._nodo_en(indice).valor

    def __setitem__(self, indice: int, valor: T) -> None:
        """Reemplaza el valor de una posición. O(n)."""
        self._nodo_en(indice).valor = valor

    def __len__(self) -> int:
        """Cantidad de elementos. O(1)."""
        return self._largo

    def __iter__(self) -> Iterator[T]:
        """Recorre de la cabeza a la cola. O(n) en total."""
        nodo = self._cabeza
        while nodo is not None:
            yield nodo.valor
            nodo = nodo.siguiente

    def __contains__(self, valor: object) -> bool:
        """Búsqueda lineal. O(n)."""
        return any(actual is valor or actual == valor for actual in self)

    def __repr__(self) -> str:
        """Representación legible. O(n)."""
        return f"ListaEnlazada({list(self)!r})"
