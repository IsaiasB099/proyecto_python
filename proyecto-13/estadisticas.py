"""Conteos sobre los registros de un log."""

import heapq
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime

from parser import Registro

PRIMER_ESTADO_ERROR = 400


def _contador() -> defaultdict:
    """Crea un diccionario cuyos conteos empiezan en cero."""
    return defaultdict(int)


@dataclass
class Estadisticas:
    """Totales acumulados de un log."""

    validas: int = 0
    omitidas: int = 0
    por_ip: defaultdict[str, int] = field(default_factory=_contador)
    por_estado: defaultdict[int, int] = field(default_factory=_contador)
    errores_por_hora: defaultdict[datetime, int] = field(default_factory=_contador)

    def agregar(self, registro: Registro) -> None:
        """Suma un registro a los conteos."""
        self.validas += 1
        self.por_ip[registro.ip] += 1
        self.por_estado[registro.estado] += 1
        if registro.estado >= PRIMER_ESTADO_ERROR:
            # Se conserva la fecha para no mezclar la misma hora de días
            # distintos. Se quita la zona: vale la hora que muestra el log.
            hora = registro.fecha.replace(
                minute=0, second=0, microsecond=0, tzinfo=None
            )
            self.errores_por_hora[hora] += 1

    def top_ips(self, cantidad: int) -> list[tuple[str, int]]:
        """Devuelve las IPs con más peticiones, de mayor a menor.

        En un empate va primero la que apareció antes en el log.
        """
        # nlargest guarda solo N elementos: no hace falta ordenar todas las IPs.
        return heapq.nlargest(cantidad, self.por_ip.items(), key=lambda par: par[1])


def calcular(registros: Iterable[Registro | None]) -> Estadisticas:
    """Acumula los conteos en una sola pasada. None es una línea mal formada."""
    # Una sola pasada porque un generador se agota al recorrerlo.
    estadisticas = Estadisticas()
    for registro in registros:
        if registro is None:
            estadisticas.omitidas += 1
        else:
            estadisticas.agregar(registro)
    return estadisticas
