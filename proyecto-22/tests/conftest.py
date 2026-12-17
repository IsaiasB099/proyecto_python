"""Datos y dobles de prueba compartidos."""

from __future__ import annotations

import pytest

from clima.modelos import Ciudad, Clima, PronosticoDia


class Reloj:
    """Reloj manual: permite vencer la caché sin esperar."""

    def __init__(self) -> None:
        self.hora = 1_000_000.0

    def __call__(self) -> float:
        return self.hora


@pytest.fixture
def reloj() -> Reloj:
    return Reloj()


@pytest.fixture
def clima() -> Clima:
    return Clima(
        ciudad=Ciudad("Asunción", "Paraguay", -25.28, -57.63),
        temperatura=31.5,
        viento=12.0,
        codigo=2,
        pronostico=(PronosticoDia("2026-01-02", 22.0, 35.0, 95),),
    )
