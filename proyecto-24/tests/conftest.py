"""Fixtures compartidas."""

import random

import pytest


@pytest.fixture(params=[1, 2, 3])
def azar(request: pytest.FixtureRequest) -> random.Random:
    """Generador con semilla fija: si algo falla, se puede repetir igual."""
    return random.Random(request.param)
