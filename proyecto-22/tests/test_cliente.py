"""Pruebas del cliente; respx responde en lugar de Open-Meteo."""

import asyncio
import time

import httpx
import pytest
import respx

from clima.cache import Cache
from clima.cliente import URL_CLIMA, URL_GEO, ClienteClima
from clima.modelos import Origen

GEO = {
    "results": [
        {
            "name": "Asunción",
            "country": "Paraguay",
            "latitude": -25.28,
            "longitude": -57.63,
        }
    ]
}
PRONOSTICO = {
    "current": {"temperature_2m": 31.5, "wind_speed_10m": 12, "weather_code": 2},
    "daily": {
        "time": ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04"],
        "temperature_2m_min": [21, 22, 23, 24],
        "temperature_2m_max": [34, 35, 36, 37],
        "weather_code": [0, 95, 3, 61],
    },
}


@pytest.fixture
def api():
    """Simula ambos servicios; una URL no prevista hace fallar la prueba."""
    with respx.mock(assert_all_called=False) as simulador:
        simulador.get(URL_GEO, name="geo").respond(json=GEO)
        simulador.get(URL_CLIMA, name="clima").respond(json=PRONOSTICO)
        yield simulador


@pytest.fixture
def esperas():
    """Registra las esperas pedidas por el cliente."""
    return []


@pytest.fixture
async def cliente(tmp_path, reloj, esperas):
    async def dormir(segundos):
        esperas.append(segundos)

    async with httpx.AsyncClient() as http:
        yield ClienteClima(http, Cache(tmp_path, 600, reloj), dormir=dormir)


async def test_consulta_en_vivo(api, cliente):
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.EN_VIVO
    assert resultado.clima.temperatura == 31.5
    assert resultado.clima.viento == 12
    # El primer día de la respuesta es hoy y no va en el pronóstico.
    assert [d.fecha for d in resultado.clima.pronostico] == [
        "2026-01-02",
        "2026-01-03",
        "2026-01-04",
    ]
    assert api["clima"].calls.last.request.url.params["latitude"] == "-25.28"


async def test_segunda_consulta_dentro_del_ttl_no_hace_peticion(
    api, cliente, reloj
):
    await cliente.obtener("Asunción")
    peticiones = api.calls.call_count
    reloj.hora += 300
    resultado = await cliente.obtener("Asunción")
    assert api.calls.call_count == peticiones
    assert resultado.origen is Origen.CACHE
    assert resultado.antiguedad == 300


async def test_vencido_el_ttl_vuelve_a_pedir(api, cliente, reloj):
    await cliente.obtener("Asunción")
    reloj.hora += 601
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.EN_VIVO
    assert api["clima"].call_count == 2


@pytest.mark.parametrize(
    "fallo",
    [httpx.ConnectError("x"), httpx.ReadTimeout("x"), httpx.Response(503),
     httpx.Response(429)],
)
async def test_reintenta_fallos_pasajeros(api, cliente, esperas, fallo):
    api["geo"].side_effect = [fallo, fallo, httpx.Response(200, json=GEO)]
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.EN_VIVO
    assert esperas == [0.5, 1.0]


async def test_se_rinde_al_agotar_los_intentos(api, cliente, esperas):
    api["geo"].respond(500)
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.ERROR
    assert "500" in resultado.error
    assert api["geo"].call_count == 3
    assert esperas == [0.5, 1.0]


async def test_no_reintenta_un_pedido_invalido(api, cliente, esperas):
    api["geo"].respond(400)
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.ERROR
    assert api["geo"].call_count == 1
    assert esperas == []


async def test_sin_red_usa_el_ultimo_dato_con_su_antiguedad(api, cliente, reloj):
    original = await cliente.obtener("Asunción")
    reloj.hora += 7200
    api["geo"].side_effect = httpx.ConnectError("x")
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.RESPALDO
    assert resultado.clima == original.clima
    assert resultado.antiguedad == 7200
    assert "sin conexión" in resultado.error


async def test_sin_red_y_sin_dato_guardado_da_error(api, cliente):
    api["geo"].side_effect = httpx.ConnectError("x")
    resultado = await cliente.obtener("Asunción")
    assert resultado.origen is Origen.ERROR
    assert resultado.clima is None


@pytest.mark.parametrize(
    "respuesta",
    [httpx.Response(200, text="<html>"), httpx.Response(200, json=[]),
     httpx.Response(200, json={"current": {}})],
)
async def test_respuesta_inesperada_da_error_claro(api, cliente, respuesta):
    api["clima"].return_value = respuesta
    resultado = await cliente.obtener("Asunción")
    assert resultado.error == "respuesta inesperada del servicio"


async def test_una_ciudad_inexistente_no_afecta_a_las_demas(api, cliente):
    def ubicar(peticion):
        existe = peticion.url.params["name"] != "Xyzzy"
        return httpx.Response(200, json=GEO if existe else {})

    api["geo"].side_effect = ubicar
    resultados = await cliente.obtener_varias(["Asunción", "Xyzzy", "Madrid"])
    assert [r.consulta for r in resultados] == ["Asunción", "Xyzzy", "Madrid"]
    assert [r.origen for r in resultados] == [
        Origen.EN_VIVO,
        Origen.ERROR,
        Origen.EN_VIVO,
    ]
    assert resultados[1].error == "ciudad no encontrada"


async def test_en_paralelo_tarda_menos_que_en_secuencia(api, cliente):
    demora = 0.1

    def con_demora(datos):
        async def responder(peticion):
            await asyncio.sleep(demora)
            return httpx.Response(200, json=datos)

        return responder

    api["geo"].side_effect = con_demora(GEO)
    api["clima"].side_effect = con_demora(PRONOSTICO)
    ciudades = [f"ciudad {n}" for n in range(6)]

    inicio = time.perf_counter()
    resultados = await cliente.obtener_varias(ciudades)
    duracion = time.perf_counter() - inicio

    assert all(r.origen is Origen.EN_VIVO for r in resultados)
    # Cada ciudad hace dos peticiones seguidas; en secuencia serían 1,2 s.
    secuencial = len(ciudades) * 2 * demora
    assert duracion < secuencial / 2
