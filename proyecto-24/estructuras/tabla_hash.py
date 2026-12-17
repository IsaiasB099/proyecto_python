"""Tabla hash con encadenamiento: un diccionario hecho a mano.

Las complejidades O(1) son promedio: si todas las claves cayeran en la misma
cubeta, cada búsqueda recorrería la cadena entera, O(n).
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Iterator
from typing import Generic, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")

_CAPACIDAD_INICIAL = 8
# Al superar este promedio de entradas por cubeta, la tabla crece. Más alto
# ahorra memoria pero alarga las cadenas.
_CARGA_MAXIMA = 0.75


class _Entrada(Generic[K, V]):
    """Un par clave-valor, enlazado con los de su misma cubeta."""

    __slots__ = ("hash", "clave", "valor", "siguiente")

    def __init__(
        self, hash_: int, clave: K, valor: V, siguiente: _Entrada[K, V] | None
    ) -> None:
        # Se guarda el hash para no recalcularlo al redimensionar.
        self.hash = hash_
        self.clave = clave
        self.valor = valor
        self.siguiente = siguiente


class TablaHash(Generic[K, V]):
    """Mapa de claves a valores. No conserva el orden de inserción."""

    def __init__(self, pares: Iterable[tuple[K, V]] = ()) -> None:
        """Crea la tabla a partir de pares (clave, valor). O(n)."""
        self._cubetas: list[_Entrada[K, V] | None] = [None] * _CAPACIDAD_INICIAL
        self._largo = 0
        for clave, valor in pares:
            self[clave] = valor

    def _buscar(self, clave: K, hash_: int) -> _Entrada[K, V] | None:
        """Busca la entrada de una clave en su cubeta. O(1) promedio."""
        entrada = self._cubetas[hash_ % len(self._cubetas)]
        while entrada is not None:
            # Comparar el hash primero es barato y descarta casi todo. El `is`
            # hace que un mismo NaN se encuentre a sí mismo, como en dict.
            if entrada.hash == hash_ and (
                entrada.clave is clave or entrada.clave == clave
            ):
                return entrada
            entrada = entrada.siguiente
        return None

    def __setitem__(self, clave: K, valor: V) -> None:
        """Agrega o reemplaza. O(1) amortizado."""
        hash_ = hash(clave)
        entrada = self._buscar(clave, hash_)
        if entrada is not None:
            entrada.valor = valor
            return
        if self._largo + 1 > len(self._cubetas) * _CARGA_MAXIMA:
            self._crecer()
        indice = hash_ % len(self._cubetas)
        self._cubetas[indice] = _Entrada(
            hash_, clave, valor, self._cubetas[indice]
        )
        self._largo += 1

    def _crecer(self) -> None:
        """Duplica las cubetas y reubica todas las entradas. O(n)."""
        # Duplicar (y no sumar una cantidad fija) hace que este costo,
        # repartido entre todas las inserciones, sea constante.
        nuevas: list[_Entrada[K, V] | None] = [None] * (2 * len(self._cubetas))
        for entrada in self._cubetas:
            while entrada is not None:
                siguiente = entrada.siguiente
                indice = entrada.hash % len(nuevas)
                entrada.siguiente = nuevas[indice]
                nuevas[indice] = entrada
                entrada = siguiente
        self._cubetas = nuevas

    def __getitem__(self, clave: K) -> V:
        """Devuelve el valor. O(1) promedio. KeyError si no está."""
        entrada = self._buscar(clave, hash(clave))
        if entrada is None:
            raise KeyError(clave)
        return entrada.valor

    def __delitem__(self, clave: K) -> None:
        """Quita una clave. O(1) promedio. KeyError si no está."""
        hash_ = hash(clave)
        buscada = self._buscar(clave, hash_)
        if buscada is None:
            raise KeyError(clave)
        indice = hash_ % len(self._cubetas)
        actual = self._cubetas[indice]
        if actual is buscada:
            self._cubetas[indice] = buscada.siguiente
        else:
            while actual is not None and actual.siguiente is not buscada:
                actual = actual.siguiente
            assert actual is not None
            actual.siguiente = buscada.siguiente
        self._largo -= 1

    def obtener(self, clave: K, defecto: V | None = None) -> V | None:
        """Como `dict.get`: devuelve `defecto` si no está. O(1) promedio."""
        entrada = self._buscar(clave, hash(clave))
        return defecto if entrada is None else entrada.valor

    def items(self) -> Iterator[tuple[K, V]]:
        """Recorre los pares (clave, valor), sin orden definido. O(n)."""
        for entrada in self._cubetas:
            while entrada is not None:
                yield entrada.clave, entrada.valor
                entrada = entrada.siguiente

    def __len__(self) -> int:
        """Cantidad de claves. O(1)."""
        return self._largo

    def __iter__(self) -> Iterator[K]:
        """Recorre las claves, sin orden definido. O(n)."""
        for clave, _ in self.items():
            yield clave

    def __contains__(self, clave: K) -> bool:
        """Indica si la clave está. O(1) promedio."""
        return self._buscar(clave, hash(clave)) is not None

    def __repr__(self) -> str:
        """Representación legible. O(n)."""
        return f"TablaHash({list(self.items())!r})"
