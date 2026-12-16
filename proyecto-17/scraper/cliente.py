"""Descarga páginas con pausas, reintentos y respeto por robots.txt."""

import logging
import time
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests

USER_AGENT = "scraper-libros-practica/1.0"

# Son fallas pasajeras: volver a pedir puede funcionar. Un 404, en cambio,
# va a seguir siendo 404, y reintentarlo solo cargaría al servidor.
CODIGOS_REINTENTABLES = frozenset({429, 500, 502, 503, 504})
ERRORES_REINTENTABLES = (
    requests.ConnectionError,
    requests.Timeout,
    requests.exceptions.ChunkedEncodingError,
)

logger = logging.getLogger(__name__)


class ErrorDescarga(Exception):
    """No se pudo descargar una URL."""

    def __init__(self, mensaje: str, codigo: int | None = None) -> None:
        super().__init__(mensaje)
        self.codigo = codigo


class Cliente:
    """Cliente HTTP que espacia las peticiones y reintenta las fallas."""

    def __init__(
        self,
        pausa: float = 1.0,
        intentos: int = 3,
        timeout: float = 10.0,
        sesion: requests.Session | None = None,
    ) -> None:
        if intentos < 1:
            raise ValueError("Hace falta al menos un intento.")
        self.pausa = pausa
        self.intentos = intentos
        self.timeout = timeout
        # La sesión reutiliza la conexión: es más rápido y pesa menos en el
        # servidor que abrir una nueva para cada página.
        self.sesion = sesion or requests.Session()
        self.sesion.headers["User-Agent"] = USER_AGENT
        self._hubo_peticion = False

    def obtener(self, url: str) -> bytes:
        """Devuelve el contenido de la URL o lanza ErrorDescarga."""
        for intento in range(1, self.intentos + 1):
            self._esperar(intento)
            codigo: int | None = None
            try:
                respuesta = self.sesion.get(url, timeout=self.timeout)
                codigo = respuesta.status_code
                respuesta.raise_for_status()
                # Bytes y no .text: el servidor no informa la codificación y
                # requests supondría latin-1, que convierte "£" en "Â£".
                return respuesta.content
            except requests.RequestException as error:
                reintentable = (
                    codigo in CODIGOS_REINTENTABLES
                    or isinstance(error, ERRORES_REINTENTABLES)
                )
                if not reintentable or intento == self.intentos:
                    raise ErrorDescarga(str(error), codigo) from error
                logger.warning(
                    "Intento %d de %d fallido: %s", intento, self.intentos, error
                )
        raise AssertionError("El bucle siempre devuelve o lanza.")

    def permite(self, url: str) -> bool:
        """Indica si robots.txt permite visitar la URL."""
        reglas = RobotFileParser()
        try:
            contenido = self.obtener(urljoin(url, "/robots.txt"))
        except ErrorDescarga as error:
            # Un 4xx significa que no hay reglas. Ante otra falla no se sabe
            # si existen, y en ese caso lo correcto es no avanzar.
            if error.codigo is not None and 400 <= error.codigo < 500:
                return error.codigo != 429
            raise
        reglas.parse(contenido.decode("utf-8", errors="replace").splitlines())
        return reglas.can_fetch(USER_AGENT, url)

    def _esperar(self, intento: int) -> None:
        """Pausa antes de pedir; la espera se duplica en cada reintento."""
        if self._hubo_peticion:
            time.sleep(self.pausa * 2 ** (intento - 1))
        self._hubo_peticion = True
