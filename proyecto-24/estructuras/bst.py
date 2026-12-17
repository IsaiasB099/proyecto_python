"""Árbol binario de búsqueda (BST), sin balanceo y sin duplicados.

Las complejidades dependen de la altura h del árbol: con datos en orden
aleatorio h ronda log n, pero con datos ya ordenados h = n.

Nada es recursivo a propósito: en un árbol degradado la recursión superaría
el límite de Python (unas 1000 llamadas) y fallaría con RecursionError.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Generic

from estructuras._tipos import C


class _Nodo(Generic[C]):
    """Un valor con sus dos hijos."""

    __slots__ = ("valor", "izquierdo", "derecho")

    def __init__(self, valor: C) -> None:
        self.valor = valor
        self.izquierdo: _Nodo[C] | None = None
        self.derecho: _Nodo[C] | None = None


class ArbolBinarioBusqueda(Generic[C]):
    """Conjunto ordenado: a la izquierda los menores, a la derecha los mayores."""

    def __init__(self, valores: Iterable[C] = ()) -> None:
        """Inserta los valores en orden. O(n·h)."""
        self._raiz: _Nodo[C] | None = None
        self._largo = 0
        for valor in valores:
            self.insertar(valor)

    def _buscar(self, valor: C) -> tuple[_Nodo[C] | None, _Nodo[C] | None]:
        """Devuelve (padre, nodo); nodo es None si el valor no está. O(h)."""
        padre: _Nodo[C] | None = None
        nodo = self._raiz
        while nodo is not None:
            if valor < nodo.valor:
                padre, nodo = nodo, nodo.izquierdo
            elif nodo.valor < valor:
                padre, nodo = nodo, nodo.derecho
            else:
                break
        return padre, nodo

    def insertar(self, valor: C) -> bool:
        """Agrega un valor; devuelve False si ya estaba. O(h)."""
        padre, existente = self._buscar(valor)
        if existente is not None:
            return False
        nuevo = _Nodo(valor)
        if padre is None:
            self._raiz = nuevo
        elif valor < padre.valor:
            padre.izquierdo = nuevo
        else:
            padre.derecho = nuevo
        self._largo += 1
        return True

    def eliminar(self, valor: C) -> None:
        """Quita un valor. O(h). KeyError si no está."""
        padre, nodo = self._buscar(valor)
        if nodo is None:
            raise KeyError(valor)

        if nodo.izquierdo is not None and nodo.derecho is not None:
            # Con dos hijos no se puede sacar el nodo sin romper el árbol. Se
            # copia su sucesor (el menor de los mayores), que conserva el
            # orden, y se saca el sucesor, que nunca tiene hijo izquierdo.
            padre, sucesor = nodo, nodo.derecho
            while sucesor.izquierdo is not None:
                padre, sucesor = sucesor, sucesor.izquierdo
            nodo.valor = sucesor.valor
            nodo = sucesor

        # Acá el nodo tiene un hijo como máximo, que ocupa su lugar.
        hijo = nodo.izquierdo if nodo.izquierdo is not None else nodo.derecho
        if padre is None:
            self._raiz = hijo
        elif padre.izquierdo is nodo:
            padre.izquierdo = hijo
        else:
            padre.derecho = hijo
        self._largo -= 1

    def minimo(self) -> C:
        """Devuelve el menor valor. O(h). ValueError si está vacío."""
        if self._raiz is None:
            raise ValueError("el árbol está vacío")
        nodo = self._raiz
        while nodo.izquierdo is not None:
            nodo = nodo.izquierdo
        return nodo.valor

    def maximo(self) -> C:
        """Devuelve el mayor valor. O(h). ValueError si está vacío."""
        if self._raiz is None:
            raise ValueError("el árbol está vacío")
        nodo = self._raiz
        while nodo.derecho is not None:
            nodo = nodo.derecho
        return nodo.valor

    def altura(self) -> int:
        """Cantidad de niveles; 0 si está vacío. O(n)."""
        niveles = 0
        nivel = [self._raiz] if self._raiz is not None else []
        while nivel:
            niveles += 1
            nivel = [
                hijo
                for nodo in nivel
                for hijo in (nodo.izquierdo, nodo.derecho)
                if hijo is not None
            ]
        return niveles

    def __len__(self) -> int:
        """Cantidad de valores. O(1)."""
        return self._largo

    def __iter__(self) -> Iterator[C]:
        """Recorre de menor a mayor (in-order). O(n), con O(h) de memoria."""
        # La lista reemplaza a la pila de llamadas de la versión recursiva.
        pendientes: list[_Nodo[C]] = []
        nodo = self._raiz
        while pendientes or nodo is not None:
            while nodo is not None:
                pendientes.append(nodo)
                nodo = nodo.izquierdo
            nodo = pendientes.pop()
            yield nodo.valor
            nodo = nodo.derecho

    def __contains__(self, valor: C) -> bool:
        """Búsqueda binaria. O(h)."""
        return self._buscar(valor)[1] is not None

    def __repr__(self) -> str:
        """Representación legible, de menor a mayor. O(n)."""
        return f"ArbolBinarioBusqueda({list(self)!r})"
