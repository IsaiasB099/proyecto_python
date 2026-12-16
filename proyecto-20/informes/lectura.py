"""Lectura y validación de los CSV de ventas."""

from pathlib import Path

import pandas as pd

from informes import ErrorInforme

COLUMNAS = ["fecha", "producto", "cantidad", "precio_unitario"]


def leer_csv(ruta: Path) -> pd.DataFrame:
    """Lee un CSV como texto y comprueba que tenga las columnas necesarias."""
    try:
        # Todo se lee como texto para que pandas no adivine tipos distintos en
        # cada archivo; la conversión se hace después, en un solo lugar.
        # utf-8-sig también acepta la marca BOM que agrega Excel al exportar.
        df = pd.read_csv(
            ruta,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
            # Sin esto, una coma de más al final de las filas correría las columnas.
            index_col=False,
        )
    except UnicodeDecodeError as error:
        raise ErrorInforme(f"{ruta.name}: el archivo no está en UTF-8") from error
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ErrorInforme(f"{ruta.name}: no es un CSV válido ({error})") from error

    df.columns = df.columns.str.strip().str.lower()
    faltantes = [columna for columna in COLUMNAS if columna not in df.columns]
    if faltantes:
        raise ErrorInforme(
            f"{ruta.name}: faltan columnas: {', '.join(faltantes)} "
            f"(encontradas: {', '.join(df.columns)})"
        )
    return df[COLUMNAS]


def leer_carpeta(carpeta: Path) -> list[pd.DataFrame]:
    """Lee todos los CSV de una carpeta, en orden alfabético."""
    if not carpeta.is_dir():
        raise ErrorInforme(f"no existe la carpeta de entrada {carpeta}")
    rutas = sorted(r for r in carpeta.iterdir() if r.suffix.lower() == ".csv")
    if not rutas:
        raise ErrorInforme(f"no hay archivos CSV en {carpeta}")
    return [leer_csv(ruta) for ruta in rutas]
