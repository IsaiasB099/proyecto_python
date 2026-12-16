"""Herramientas compartidas: un servidor simulado, sin red ni esperas."""

from collections.abc import Callable
from pathlib import Path

import pytest
import requests

from scraper import cliente as modulo_cliente
from scraper.cliente import Cliente

FIXTURE = Path(__file__).parent / "fixtures" / "pagina_ejemplo.html"


class SesionFalsa(requests.Session):
    """Responde con valores preparados: bytes, un código HTTP o un error."""

    def __init__(self, respuestas: dict[str, list]) -> None:
        super().__init__()
        self.respuestas = respuestas
        self.pedidas: list[str] = []

    def get(self, url: str, **kwargs) -> requests.Response:
        self.pedidas.append(url)
        # Lo que no está preparado es un 404, como en un sitio real.
        cola = self.respuestas.get(url, [404])
        valor = cola.pop(0) if len(cola) > 1 else cola[0]
        if isinstance(valor, Exception):
            raise valor
        respuesta = requests.Response()
        respuesta.url = url
        respuesta.status_code = valor if isinstance(valor, int) else 200
        respuesta._content = valor if isinstance(valor, bytes) else b""
        return respuesta


@pytest.fixture
def html() -> bytes:
    """Página 2 real del catálogo, guardada en disco."""
    return FIXTURE.read_bytes()


@pytest.fixture
def esperas(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Reemplaza las pausas por una lista con su duración."""
    registradas: list[float] = []
    monkeypatch.setattr(modulo_cliente.time, "sleep", registradas.append)
    return registradas


@pytest.fixture
def crear_cliente(esperas: list[float]) -> Callable[[dict[str, list]], Cliente]:
    """Crea clientes conectados al servidor simulado."""
    return lambda respuestas: Cliente(sesion=SesionFalsa(respuestas))
