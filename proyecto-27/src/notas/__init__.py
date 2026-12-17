"""Notas de consola guardadas en SQLite."""

from importlib.metadata import version

# Se lee de los metadatos instalados para que el número viva en un solo lugar:
# pyproject.toml.
__version__ = version("notas-cli")
