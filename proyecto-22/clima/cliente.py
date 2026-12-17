"""Peticiones a Open-Meteo con reintentos, caché y concurrencia."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable, Iterable
from typing import Any

import httpx

from clima.cache import Cache
from clima.modelos import Ciudad, Clima, Origen, PronosticoDia, Resultado

URL_GEO = "https://geocoding-api.open-meteo.com/v1/search"
URL_CLIMA = "https://api.open-meteo.com/v1/forecast"
DIAS_PRONOSTICO = 3


class ErrorClima(Exception):
    """No se pudo obtener el clima; el mensaje es apto para mostrar."""


class ClienteClima:
    """Obtiene el clima de una o varias ciudades."""

    def __init__(
        self,
        http: httpx.AsyncClient,
        cache: Cache,
        intentos: int = 3,
        espera_base: float = 0.5,
        dormir: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._http = http
        self._cache = cache
        self._intentos = intentos
        self._espera_base = espera_base
        self._dormir = dormir

    async def obtener_varias(self, consultas: Iterable[str]) -> list[Resultado]:
        """Consulta todas las ciudades a la vez, conservando el orden."""
        # obtener() convierte los fallos en Resultado, así que una ciudad con
        # problemas no cancela a las demás.
        return await asyncio.gather(*(self.obtener(c) for c in consultas))

    async def obtener(self, consulta: str) -> Resultado:
        """Devuelve el clima de la caché, de la red o del último guardado."""
        entrada = self._cache.leer(consulta)
        if entrada and entrada.vigente:
            return Resultado(
                consulta, Origen.CACHE, entrada.clima, entrada.antiguedad
            )
        try:
            ciudad = await self._ubicar(consulta)
            clima = await self._consultar_clima(ciudad)
        except ErrorClima as error:
            if entrada:
                return Resultado(
                    consulta,
                    Origen.RESPALDO,
                    entrada.clima,
                    entrada.antiguedad,
                    str(error),
                )
            return Resultado(consulta, Origen.ERROR, error=str(error))
        self._cache.guardar(consulta, clima)
        return Resultado(consulta, Origen.EN_VIVO, clima)

    async def _ubicar(self, consulta: str) -> Ciudad:
        """Traduce un nombre a coordenadas: el pronóstico no acepta nombres."""
        datos = await self._pedir(
            URL_GEO, {"name": consulta, "count": 1, "language": "es"}
        )
        try:
            # Open-Meteo omite "results" cuando no hay coincidencias.
            encontrados = datos.get("results")
            if not encontrados:
                raise ErrorClima("ciudad no encontrada")
            lugar = encontrados[0]
            return Ciudad(
                nombre=lugar["name"],
                pais=lugar.get("country", ""),
                latitud=lugar["latitude"],
                longitud=lugar["longitude"],
            )
        except (AttributeError, KeyError, IndexError, TypeError) as error:
            raise ErrorClima("respuesta inesperada del servicio") from error

    async def _consultar_clima(self, ciudad: Ciudad) -> Clima:
        """Pide el clima actual y el pronóstico de los próximos días."""
        datos = await self._pedir(
            URL_CLIMA,
            {
                "latitude": ciudad.latitud,
                "longitude": ciudad.longitud,
                "current": "temperature_2m,wind_speed_10m,weather_code",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min",
                # Sin esto los días se cortan según UTC, no según la ciudad.
                "timezone": "auto",
                # El primer día es hoy: se pide uno más y se descarta.
                "forecast_days": DIAS_PRONOSTICO + 1,
            },
        )
        try:
            actual, diario = datos["current"], datos["daily"]
            dias = zip(
                diario["time"],
                diario["temperature_2m_min"],
                diario["temperature_2m_max"],
                diario["weather_code"],
                strict=True,
            )
            return Clima(
                ciudad=ciudad,
                temperatura=float(actual["temperature_2m"]),
                viento=float(actual["wind_speed_10m"]),
                codigo=int(actual["weather_code"]),
                pronostico=tuple(
                    PronosticoDia(fecha, float(minima), float(maxima), int(codigo))
                    for fecha, minima, maxima, codigo in list(dias)[1:]
                ),
            )
        except (KeyError, TypeError, ValueError) as error:
            raise ErrorClima("respuesta inesperada del servicio") from error

    async def _pedir(self, url: str, parametros: dict[str, Any]) -> Any:
        """Hace un GET y reintenta solo los fallos que pueden ser pasajeros."""
        motivo = ""
        for intento in range(self._intentos):
            if intento:
                # Espera creciente (0,5 s, 1 s, 2 s...): le da tiempo a
                # recuperarse al servicio en vez de insistirle enseguida.
                await self._dormir(self._espera_base * 2 ** (intento - 1))
            try:
                respuesta = await self._http.get(url, params=parametros)
            except httpx.TimeoutException:
                motivo = "el servicio tardó demasiado en responder"
                continue
            except httpx.TransportError:
                motivo = "sin conexión con el servicio"
                continue
            if respuesta.status_code == 429 or respuesta.status_code >= 500:
                motivo = f"el servicio respondió {respuesta.status_code}"
                continue
            if not respuesta.is_success:
                # Otro 4xx es un pedido mal hecho: repetirlo daría lo mismo.
                raise ErrorClima(f"el servicio respondió {respuesta.status_code}")
            try:
                return respuesta.json()
            except ValueError as error:
                raise ErrorClima("respuesta inesperada del servicio") from error
        raise ErrorClima(motivo)
