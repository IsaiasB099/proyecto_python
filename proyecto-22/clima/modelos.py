"""Estructuras de datos que comparten el cliente, la caché y la vista."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any


@dataclass(frozen=True)
class Ciudad:
    """Ciudad ya ubicada por la geocodificación."""

    nombre: str
    pais: str
    latitud: float
    longitud: float


@dataclass(frozen=True)
class PronosticoDia:
    """Pronóstico resumido de un día (fecha en formato ISO)."""

    fecha: str
    minima: float
    maxima: float
    codigo: int


@dataclass(frozen=True)
class Clima:
    """Clima actual de una ciudad y sus próximos días."""

    ciudad: Ciudad
    temperatura: float
    viento: float
    codigo: int
    pronostico: tuple[PronosticoDia, ...]

    def a_dict(self) -> dict[str, Any]:
        """Convierte a tipos simples para guardarlo como JSON."""
        return asdict(self)

    @classmethod
    def desde_dict(cls, datos: dict[str, Any]) -> Clima:
        """Reconstruye el objeto a partir de lo guardado en JSON."""
        return cls(
            ciudad=Ciudad(**datos["ciudad"]),
            temperatura=datos["temperatura"],
            viento=datos["viento"],
            codigo=datos["codigo"],
            pronostico=tuple(PronosticoDia(**dia) for dia in datos["pronostico"]),
        )


class Origen(Enum):
    """De dónde salió el dato que se muestra."""

    EN_VIVO = "en vivo"
    CACHE = "caché"
    RESPALDO = "guardado"
    ERROR = "error"


@dataclass(frozen=True)
class Resultado:
    """Resultado por ciudad; con RESPALDO trae el dato y también el error."""

    consulta: str
    origen: Origen
    clima: Clima | None = None
    antiguedad: float = 0.0
    error: str | None = None
