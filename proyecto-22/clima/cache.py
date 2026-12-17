"""Caché en disco con expiración: un archivo JSON por ciudad."""

from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote

from clima.modelos import Clima


@dataclass(frozen=True)
class Entrada:
    """Dato guardado, con su edad y si todavía está dentro del TTL."""

    clima: Clima
    antiguedad: float
    vigente: bool


class Cache:
    """Guarda el último clima de cada ciudad."""

    def __init__(
        self,
        carpeta: Path,
        ttl: float = 600,
        ahora: Callable[[], float] = time.time,
    ) -> None:
        # El reloj se recibe como parámetro para que las pruebas puedan
        # "adelantar" el tiempo sin esperar de verdad. Se usa time.time y no
        # monotonic porque la hora tiene que valer entre ejecuciones.
        self._carpeta = carpeta
        self._ttl = ttl
        self._ahora = ahora

    def _ruta(self, consulta: str) -> Path:
        # quote evita que un nombre con "/" escriba fuera de la carpeta.
        clave = quote(consulta.strip().casefold(), safe="")
        return self._carpeta / f"{clave}.json"

    def leer(self, consulta: str) -> Entrada | None:
        """Devuelve la entrada aunque esté vencida, o None si no hay.

        No borra lo vencido: es justo lo que se muestra cuando no hay red.
        """
        try:
            datos = json.loads(self._ruta(consulta).read_text(encoding="utf-8"))
            clima = Clima.desde_dict(datos["clima"])
            edad = self._ahora() - float(datos["guardado"])
        except (OSError, ValueError, KeyError, TypeError):
            # Un archivo ausente o corrupto equivale a no tener caché.
            return None
        # Una edad negativa significa que cambió el reloj del sistema: sin el
        # límite inferior, el dato podría parecer vigente indefinidamente.
        return Entrada(clima, max(edad, 0.0), 0 <= edad < self._ttl)

    def guardar(self, consulta: str, clima: Clima) -> None:
        """Guarda el clima con la hora actual."""
        ruta = self._ruta(consulta)
        temporal = ruta.with_suffix(".tmp")
        contenido = {"guardado": self._ahora(), "clima": clima.a_dict()}
        try:
            self._carpeta.mkdir(parents=True, exist_ok=True)
            # Escribir aparte y renombrar evita dejar un JSON a medias, que
            # haría perder el dato anterior si el programa se corta.
            temporal.write_text(
                json.dumps(contenido, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            temporal.replace(ruta)
        except OSError:
            # La caché es una mejora: si el disco falla, el dato recién
            # obtenido se muestra igual.
            pass
