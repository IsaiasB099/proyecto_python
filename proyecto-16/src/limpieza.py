"""Carga y limpieza del catálogo: cada función toma una sola decisión."""

from pathlib import Path

import pandas as pd

COLUMNAS_TEXTO = ["director", "cast", "country", "rating"]
SIN_DATO = "Sin dato"


def cargar(ruta: Path) -> pd.DataFrame:
    """Lee el CSV original sin modificarlo."""
    # Solo la celda vacía cuenta como nula: por defecto pandas también convierte
    # textos como "NA" o "None", que podrían ser títulos legítimos.
    return pd.read_csv(ruta, keep_default_na=False, na_values=[""], encoding="utf-8")


def quitar_espacios(df: pd.DataFrame) -> pd.DataFrame:
    """Quita los espacios sobrantes en los extremos de las columnas de texto."""
    df = df.copy()
    # Va primero: " May 1, 2019" no se podría convertir a fecha, y dos filas
    # iguales parecerían distintas.
    for columna in df.select_dtypes(include=["object", "string"]):
        df[columna] = df[columna].str.strip()
    return df


def quitar_duplicados(df: pd.DataFrame) -> pd.DataFrame:
    """Elimina las filas que repiten todo salvo el identificador."""
    # show_id es único en cada fila y por eso oculta los duplicados. El resto
    # tiene que coincidir completo: las versiones dobladas comparten sinopsis,
    # pero son entradas distintas del catálogo.
    columnas = [columna for columna in df.columns if columna != "show_id"]
    return df.drop_duplicates(subset=columnas).reset_index(drop=True)


def convertir_fechas(df: pd.DataFrame) -> pd.DataFrame:
    """Convierte date_added a fecha y agrega el año de incorporación."""
    df = df.copy()
    # Sin errors="coerce": un formato inesperado debe avisar, no volverse nulo.
    df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y")
    # Int64 (con mayúscula) admite nulos; int64 obligaría a inventar un año.
    df["anio_agregado"] = df["date_added"].dt.year.astype("Int64")
    return df


def separar_duracion(df: pd.DataFrame) -> pd.DataFrame:
    """Separa la duración en minutos (películas) y temporadas (series)."""
    df = df.copy()
    # Una sola columna numérica mezclaría unidades, y su promedio no diría nada.
    for columna, patron in {
        "minutos": r"^(\d+) min$",
        "temporadas": r"^(\d+) Seasons?$",
    }.items():
        df[columna] = df["duration"].str.extract(patron, expand=False).astype("Int64")
    return df.drop(columns="duration")


def completar_nulos(df: pd.DataFrame) -> pd.DataFrame:
    """Marca los textos faltantes con una etiqueta explícita."""
    df = df.copy()
    # Borrar las filas sin director perdería casi un tercio del catálogo. Las
    # fechas quedan nulas: cualquier valor de relleno sería inventado.
    df[COLUMNAS_TEXTO] = df[COLUMNAS_TEXTO].fillna(SIN_DATO)
    return df


def limpiar(df: pd.DataFrame) -> pd.DataFrame:
    """Aplica todos los pasos de limpieza en orden."""
    return (
        df.pipe(quitar_espacios)
        .pipe(quitar_duplicados)
        .pipe(convertir_fechas)
        .pipe(separar_duracion)
        .pipe(completar_nulos)
    )
