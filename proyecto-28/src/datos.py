"""Carga, validación y separación de los datos del Titanic."""

from pathlib import Path
from typing import NamedTuple

import pandas as pd
from sklearn.model_selection import train_test_split

OBJETIVO = "Survived"
# Pclass va con las numéricas porque sus valores tienen orden (1.ª, 2.ª, 3.ª).
NUMERICAS = ["Pclass", "Age", "SibSp", "Parch", "Fare"]
CATEGORICAS = ["Sex", "Embarked"]
VARIABLES = NUMERICAS + CATEGORICAS


class ErrorDatos(Exception):
    """El CSV no existe o no tiene el contenido esperado."""


class Particion(NamedTuple):
    """Datos separados en entrenamiento y prueba."""

    x_entrenamiento: pd.DataFrame
    x_prueba: pd.DataFrame
    y_entrenamiento: pd.Series
    y_prueba: pd.Series


def leer_csv(ruta: Path) -> pd.DataFrame:
    """Lee un CSV con al menos una fila."""
    try:
        datos = pd.read_csv(ruta)
    except OSError as error:
        raise ErrorDatos(f"no se pudo leer {ruta}: {error.strerror}") from error
    except (pd.errors.ParserError, pd.errors.EmptyDataError, UnicodeError) as error:
        raise ErrorDatos(f"{ruta} no es un CSV válido: {error}") from error
    if datos.empty:
        raise ErrorDatos(f"{ruta} no tiene filas")
    return datos


def extraer_variables(datos: pd.DataFrame) -> pd.DataFrame:
    """Devuelve solo las variables del modelo, con tipos uniformes."""
    faltantes = [columna for columna in VARIABLES if columna not in datos.columns]
    if faltantes:
        raise ErrorDatos(f"faltan columnas: {', '.join(faltantes)}")

    variables = datos[VARIABLES].copy()
    for columna in NUMERICAS:
        try:
            variables[columna] = pd.to_numeric(variables[columna]).astype(float)
        except (ValueError, TypeError) as error:
            raise ErrorDatos(f"la columna {columna} tiene valores no numéricos") from error
    # En un CSV chico una columna toda vacía se lee como float; sin fijar el
    # tipo, el modelo recibiría números donde aprendió textos.
    variables[CATEGORICAS] = variables[CATEGORICAS].astype(object)
    return variables


def cargar_entrenamiento(ruta: Path) -> tuple[pd.DataFrame, pd.Series]:
    """Carga un CSV etiquetado y separa las variables del objetivo."""
    datos = leer_csv(ruta)
    if OBJETIVO not in datos.columns:
        raise ErrorDatos(f"falta la columna {OBJETIVO}")
    if not datos[OBJETIVO].isin([0, 1]).all():
        raise ErrorDatos(f"la columna {OBJETIVO} solo admite 0 y 1")
    return extraer_variables(datos), datos[OBJETIVO].astype(int)


def separar(
    x: pd.DataFrame, y: pd.Series, semilla: int, proporcion_prueba: float = 0.2
) -> Particion:
    """Separa entrenamiento y prueba conservando la proporción de clases."""
    return Particion(
        *train_test_split(
            x, y, test_size=proporcion_prueba, stratify=y, random_state=semilla
        )
    )
