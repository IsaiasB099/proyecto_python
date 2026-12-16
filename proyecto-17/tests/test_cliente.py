"""Pruebas de reintentos, pausas y robots.txt."""

import pytest
import requests

from scraper.cliente import USER_AGENT, ErrorDescarga

URL = "https://ejemplo.test/pagina"
ROBOTS = "https://ejemplo.test/robots.txt"


def test_envia_user_agent_propio(crear_cliente) -> None:
    assert crear_cliente({}).sesion.headers["User-Agent"] == USER_AGENT


def test_pausa_entre_peticiones_pero_no_antes_de_la_primera(
    crear_cliente, esperas
) -> None:
    cliente = crear_cliente({URL: [b"ok"]})
    cliente.obtener(URL)
    assert esperas == []
    cliente.obtener(URL)
    assert esperas == [1.0]


@pytest.mark.parametrize("falla", [503, 429, requests.Timeout(), requests.ConnectionError()])
def test_reintenta_fallas_pasajeras(crear_cliente, esperas, falla) -> None:
    cliente = crear_cliente({URL: [falla, falla, b"ok"]})
    assert cliente.obtener(URL) == b"ok"
    assert esperas == [2.0, 4.0]


def test_se_rinde_tras_el_ultimo_intento(crear_cliente) -> None:
    cliente = crear_cliente({URL: [503]})
    with pytest.raises(ErrorDescarga) as info:
        cliente.obtener(URL)
    assert info.value.codigo == 503
    assert len(cliente.sesion.pedidas) == 3


def test_no_reintenta_un_404(crear_cliente) -> None:
    cliente = crear_cliente({})
    with pytest.raises(ErrorDescarga) as info:
        cliente.obtener(URL)
    assert info.value.codigo == 404
    assert len(cliente.sesion.pedidas) == 1


@pytest.mark.parametrize(
    ("robots", "esperado"),
    [
        (404, True),
        (b"User-agent: *\nDisallow: /privado", True),
        (b"User-agent: *\nDisallow: /", False),
    ],
)
def test_respeta_robots(crear_cliente, robots, esperado) -> None:
    assert crear_cliente({ROBOTS: [robots]}).permite(URL) is esperado


def test_robots_inaccesible_no_se_toma_como_permiso(crear_cliente) -> None:
    with pytest.raises(ErrorDescarga):
        crear_cliente({ROBOTS: [503]}).permite(URL)
