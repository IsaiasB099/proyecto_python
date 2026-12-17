"""Tipos compartidos por las estructuras que ordenan sus valores."""

from typing import Any, Protocol, TypeVar


class Comparable(Protocol):
    """Cualquier tipo que se pueda comparar con `<`."""

    def __lt__(self, otro: Any, /) -> bool:
        """Indica si va antes que el otro."""
        ...


C = TypeVar("C", bound=Comparable)
