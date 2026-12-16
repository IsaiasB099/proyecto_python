"""Genera el informe de ventas en Excel a partir de los CSV de una carpeta."""

import argparse
import re
import sys
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from informes import ErrorInforme
from informes.excel import generar_excel
from informes.lectura import leer_carpeta
from informes.transformacion import limpiar, resumir_por_mes, resumir_por_producto, unir

# Relativa a este archivo para que funcione desde cualquier carpeta.
CONFIG_POR_DEFECTO = Path(__file__).parent / "config.toml"


@dataclass(frozen=True)
class Config:
    """Opciones del informe."""

    entrada: Path
    salida: Path
    moneda: str
    color_encabezado: str


def cargar_config(ruta: Path) -> Config:
    """Lee el archivo .toml y valida sus valores."""
    try:
        with ruta.open("rb") as archivo:
            datos = tomllib.load(archivo)
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as error:
        raise ErrorInforme(f"{ruta.name} no es un TOML válido: {error}") from error

    def texto(seccion: str, clave: str) -> str:
        tabla = datos.get(seccion)
        valor = tabla.get(clave) if isinstance(tabla, dict) else None
        if not isinstance(valor, str) or not valor:
            raise ErrorInforme(f"{ruta.name}: falta el texto '{clave}' en [{seccion}]")
        return valor

    color = texto("formato", "color_encabezado")
    if not re.fullmatch(r"[0-9A-Fa-f]{6}", color):
        raise ErrorInforme(
            f"{ruta.name}: color_encabezado debe ser RRGGBB, no '{color}'"
        )
    return Config(
        entrada=ruta.parent / texto("rutas", "entrada"),
        salida=ruta.parent / texto("rutas", "salida"),
        moneda=texto("formato", "moneda"),
        color_encabezado=color,
    )


def main(argv: Sequence[str] | None = None) -> int:
    """Ejecuta el programa y devuelve el código de salida."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config",
        type=Path,
        default=CONFIG_POR_DEFECTO,
        help="archivo de configuración (por defecto: config.toml)",
    )
    args = parser.parse_args(argv)

    try:
        config = cargar_config(args.config)
        tablas = leer_carpeta(config.entrada)
        ventas, descartadas = limpiar(unir(tablas))
        generar_excel(
            ventas,
            resumir_por_producto(ventas),
            resumir_por_mes(ventas),
            config.salida,
            config.moneda,
            config.color_encabezado,
        )
    except ErrorInforme as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        # En Windows, guardar falla si el informe anterior está abierto en Excel.
        print(f"No se pudo leer o escribir un archivo: {error}", file=sys.stderr)
        return 1

    print(f"Archivos leídos: {len(tablas)}")
    print(f"Ventas válidas: {len(ventas)} | filas descartadas: {descartadas}")
    print(f"Informe generado: {config.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
