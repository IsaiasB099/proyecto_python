"""Heap mínimo: siempre da acceso inmediato al menor valor.

Es un árbol binario completo guardado en una lista. Como no tiene huecos, no
hacen falta punteros: los hijos de `i` están en `2i + 1` y `2i + 2`.
"""

from collections.abc import Iterable, Iterator
from typing import Generic

from estructuras._tipos import C


class Heap(Generic[C]):
    """Cada padre es menor o igual que sus hijos. Admite duplicados."""

    def __init__(self, valores: Iterable[C] = ()) -> None:
        """Construye el heap. O(n), mejor que n inserciones: O(n log n)."""
        self._datos: list[C] = list(valores)
        # Las hojas ya son heaps válidos, así que se arranca en el último
        # padre. La mayoría de los nodos están abajo y se mueven poco: por
        # eso el total es O(n).
        for indice in reversed(range(len(self._datos) // 2)):
            self._hundir(indice)

    def insertar(self, valor: C) -> None:
        """Agrega un valor. O(log n)."""
        self._datos.append(valor)
        self._subir(len(self._datos) - 1)

    def extraer_minimo(self) -> C:
        """Quita y devuelve el menor. O(log n). IndexError si está vacío."""
        if not self._datos:
            raise IndexError("el heap está vacío")
        # Se trae el último a la raíz porque quitar del final de una lista es
        # O(1) y no deja huecos en el árbol.
        ultimo = self._datos.pop()
        if not self._datos:
            return ultimo
        menor = self._datos[0]
        self._datos[0] = ultimo
        self._hundir(0)
        return menor

    def minimo(self) -> C:
        """Devuelve el menor sin quitarlo. O(1). IndexError si está vacío."""
        if not self._datos:
            raise IndexError("el heap está vacío")
        return self._datos[0]

    def _subir(self, indice: int) -> None:
        """Sube un valor mientras sea menor que su padre. O(log n)."""
        datos = self._datos
        while indice > 0:
            padre = (indice - 1) // 2
            if not datos[indice] < datos[padre]:
                break
            datos[indice], datos[padre] = datos[padre], datos[indice]
            indice = padre

    def _hundir(self, indice: int) -> None:
        """Baja un valor mientras algún hijo sea menor. O(log n)."""
        datos = self._datos
        while (hijo := 2 * indice + 1) < len(datos):
            # Hay que subir al menor de los dos hijos: si subiera el mayor,
            # quedaría por encima de su hermano menor.
            if hijo + 1 < len(datos) and datos[hijo + 1] < datos[hijo]:
                hijo += 1
            if not datos[hijo] < datos[indice]:
                break
            datos[indice], datos[hijo] = datos[hijo], datos[indice]
            indice = hijo

    def __len__(self) -> int:
        """Cantidad de valores. O(1)."""
        return len(self._datos)

    def __iter__(self) -> Iterator[C]:
        """Recorre en el orden interno, que NO es el ordenado. O(n)."""
        return iter(self._datos)

    def __contains__(self, valor: object) -> bool:
        """Búsqueda lineal: el heap solo ordena padres con hijos. O(n)."""
        return valor in self._datos

    def __repr__(self) -> str:
        """Representación legible, en el orden interno. O(n)."""
        return f"Heap({self._datos!r})"
