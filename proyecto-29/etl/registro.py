"""Logging en JSON y resumen de cada ejecución."""

import json
import logging
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone

from etl.cargar import Elemento
from etl.transformar import Autor

logger = logging.getLogger("etl")


class FormatoJson(logging.Formatter):
    """Una línea JSON por evento, fácil de filtrar con otras herramientas."""

    def format(self, record: logging.LogRecord) -> str:
        """Convierte el registro en JSON."""
        evento = {
            "hora": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "nivel": record.levelname,
            "evento": record.getMessage(),
            **getattr(record, "datos", {}),
        }
        return json.dumps(evento, ensure_ascii=False)


def configurar_logging(nivel: int = logging.INFO) -> None:
    """Envía los eventos del pipeline a stderr."""
    manejador = logging.StreamHandler()
    manejador.setFormatter(FormatoJson())
    # Solo el logger propio: configurar el raíz sumaría los mensajes de httpx.
    logger.handlers = [manejador]
    logger.setLevel(nivel)


@dataclass(frozen=True)
class Fallo:
    """Una petición que no se pudo completar."""

    ruta: str
    error: str


@dataclass
class Resumen:
    """Cuenta lo procesado. Se puede usar desde varios hilos."""

    modo: str
    citas: int = 0
    autores: int = 0
    fallos: list[Fallo] = field(default_factory=list)
    # `x += 1` es leer, sumar y escribir: sin candado, dos hilos pueden
    # pisarse y perder una cuenta.
    _candado: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def anotar_carga(self, ruta: str, elemento: Elemento) -> None:
        """Registra un elemento ya guardado."""
        with self._candado:
            if isinstance(elemento, Autor):
                self.autores += 1
            else:
                self.citas += len(elemento)
        logger.debug("cargado", extra={"datos": {"modo": self.modo, "ruta": ruta}})

    def anotar_fallo(self, ruta: str, error: Exception) -> None:
        """Registra un error sin interrumpir el resto."""
        # El tipo va incluido porque algunos errores no traen mensaje.
        detalle = f"{type(error).__name__}: {error}"
        with self._candado:
            self.fallos.append(Fallo(ruta, detalle))
        logger.error(
            "fallo",
            extra={"datos": {"modo": self.modo, "ruta": ruta, "error": detalle}},
        )
