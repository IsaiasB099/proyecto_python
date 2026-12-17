"""Preprocesado y modelos candidatos."""

from sklearn.base import ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.datos import CATEGORICAS, NUMERICAS

REFERENCIA = "Referencia (clase mayoritaria)"


def crear_preprocesador() -> ColumnTransformer:
    """Completa nulos, escala las numéricas y codifica las categóricas."""
    numericas = Pipeline(
        [
            # La mediana resiste los valores extremos de Fare; la media no.
            ("nulos", SimpleImputer(strategy="median")),
            ("escalado", StandardScaler()),
        ]
    )
    categoricas = Pipeline(
        [
            ("nulos", SimpleImputer(strategy="most_frequent")),
            # Un dato nuevo puede traer una categoría nunca vista: se codifica
            # con ceros en vez de abortar la predicción.
            ("codificacion", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        [("num", numericas, NUMERICAS), ("cat", categoricas, CATEGORICAS)]
    )


def crear_pipeline(modelo: ClassifierMixin) -> Pipeline:
    """Une preprocesado y modelo.

    Al ir juntos, la validación cruzada reajusta el preprocesado en cada
    partición y no se filtran datos de validación.
    """
    return Pipeline([("preprocesado", crear_preprocesador()), ("modelo", modelo)])


def crear_candidatos(semilla: int) -> dict[str, Pipeline]:
    """Devuelve los modelos a comparar, incluida la referencia."""
    modelos: dict[str, ClassifierMixin] = {
        REFERENCIA: DummyClassifier(strategy="most_frequent"),
        "Regresión logística": LogisticRegression(max_iter=1000),
        "Random forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=3, random_state=semilla
        ),
        "Gradient boosting": GradientBoostingClassifier(random_state=semilla),
    }
    return {nombre: crear_pipeline(modelo) for nombre, modelo in modelos.items()}
