"""Pruebas de los criterios de aceptación."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src import entrenar as modulo_entrenar
from src import predecir as modulo_predecir
from src.datos import (
    NUMERICAS,
    ErrorDatos,
    Particion,
    cargar_entrenamiento,
    extraer_variables,
    leer_csv,
    separar,
)
from src.entrenar import RUTA_DATOS, SEMILLA, Resultado, entrenar
from src.pipeline import REFERENCIA, crear_candidatos

Datos = tuple[pd.DataFrame, pd.Series]


@pytest.fixture(scope="module")
def datos() -> Datos:
    return cargar_entrenamiento(RUTA_DATOS)


@pytest.fixture(scope="module")
def resultado(datos: Datos) -> Resultado:
    return entrenar(*datos)


@pytest.fixture(scope="module")
def ruta_modelo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Modelo entrenado con el comando real, fuera de la carpeta del proyecto."""
    carpeta = tmp_path_factory.mktemp("entrenamiento")
    modelo = carpeta / "modelo.joblib"
    codigo = modulo_entrenar.main(
        ["--modelo", str(modelo), "--informes", str(carpeta / "informes")]
    )
    assert codigo == 0
    assert (carpeta / "informes" / "matriz_confusion.png").stat().st_size > 0
    assert "Modelo elegido" in (carpeta / "informes" / "metricas.md").read_text("utf-8")
    return modelo


@pytest.fixture
def pasajeros() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Nombre": ["Ana", "Bruno"],
            "Pclass": [1, 3],
            "Sex": ["female", "male"],
            "Age": [29, None],
            "SibSp": [0, 1],
            "Parch": [0, 0],
            "Fare": [80.0, 7.25],
            "Embarked": ["C", "S"],
        }
    )


# --- Misma semilla, mismos resultados ---


def test_misma_semilla_mismos_resultados(datos: Datos, resultado: Resultado) -> None:
    otro = entrenar(*datos)
    pd.testing.assert_frame_equal(otro.comparacion, resultado.comparacion)
    assert otro.ganador == resultado.ganador
    assert otro.metricas_prueba == resultado.metricas_prueba
    np.testing.assert_array_equal(
        otro.pipeline.predict_proba(datos[0]), resultado.pipeline.predict_proba(datos[0])
    )


@pytest.mark.parametrize("nombre", list(crear_candidatos(SEMILLA)))
def test_cada_candidato_es_reproducible(nombre: str, datos: Datos) -> None:
    x, y = datos
    primera, segunda = (
        crear_candidatos(SEMILLA)[nombre].fit(x, y).predict_proba(x) for _ in range(2)
    )
    np.testing.assert_array_equal(primera, segunda)


# --- El conjunto de prueba no interviene en el ajuste ---


def test_particion_estratificada_y_sin_solapamiento(datos: Datos) -> None:
    x, y = datos
    partes = separar(x, y, SEMILLA)
    assert partes.x_entrenamiento.index.intersection(partes.x_prueba.index).empty
    assert len(partes.x_entrenamiento) + len(partes.x_prueba) == len(x)
    assert partes.y_prueba.mean() == pytest.approx(y.mean(), abs=0.01)


def test_alterar_la_prueba_no_cambia_el_modelo(
    datos: Datos, resultado: Resultado, monkeypatch: pytest.MonkeyPatch
) -> None:
    def separar_con_prueba_alterada(
        x: pd.DataFrame, y: pd.Series, semilla: int
    ) -> Particion:
        partes = separar(x, y, semilla)
        x_prueba = partes.x_prueba.copy()
        x_prueba[NUMERICAS] = 1_000_000.0
        x_prueba["Sex"] = "otro"
        return partes._replace(x_prueba=x_prueba, y_prueba=1 - partes.y_prueba)

    monkeypatch.setattr(modulo_entrenar, "separar", separar_con_prueba_alterada)
    alterado = entrenar(*datos)

    # Si las métricas no cambiaran, la alteración no habría llegado al modelo.
    assert alterado.metricas_prueba != resultado.metricas_prueba
    assert alterado.ganador == resultado.ganador
    pd.testing.assert_frame_equal(alterado.comparacion, resultado.comparacion)
    np.testing.assert_array_equal(
        alterado.pipeline.predict_proba(datos[0]),
        resultado.pipeline.predict_proba(datos[0]),
    )


def test_preprocesado_ajustado_solo_con_entrenamiento(
    datos: Datos, resultado: Resultado
) -> None:
    entrenamiento = separar(*datos, SEMILLA).x_entrenamiento[NUMERICAS]
    medianas = entrenamiento.median()
    numericas = resultado.pipeline["preprocesado"].named_transformers_["num"]
    np.testing.assert_allclose(numericas["nulos"].statistics_, medianas)
    np.testing.assert_allclose(
        numericas["escalado"].mean_, entrenamiento.fillna(medianas).mean()
    )


# --- Comparación de modelos ---


def test_compara_tres_modelos_y_supera_la_referencia(resultado: Resultado) -> None:
    f1 = resultado.comparacion["f1"]
    modelos = f1.drop(REFERENCIA)
    assert len(modelos) >= 3
    assert resultado.ganador == modelos.idxmax()
    assert modelos.min() > f1[REFERENCIA]
    assert (
        resultado.metricas_prueba["accuracy"]
        > resultado.comparacion.loc[REFERENCIA, "accuracy"]
    )


# --- Predicción con un CSV nuevo ---


def test_predecir_csv_nuevo(
    ruta_modelo: Path, pasajeros: pd.DataFrame, tmp_path: Path
) -> None:
    entrada, salida = tmp_path / "nuevos.csv", tmp_path / "salida.csv"
    pasajeros.to_csv(entrada, index=False)
    codigo = modulo_predecir.main(
        [str(entrada), "-o", str(salida), "--modelo", str(ruta_modelo)]
    )
    assert codigo == 0
    predichos = pd.read_csv(salida)
    assert predichos["Nombre"].tolist() == ["Ana", "Bruno"]
    assert predichos["prediccion"].tolist() == [1, 0]
    assert predichos["probabilidad"].between(0, 1).all()


def test_predecir_escribe_en_pantalla(
    ruta_modelo: Path,
    pasajeros: pd.DataFrame,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    entrada = tmp_path / "nuevos.csv"
    pasajeros.to_csv(entrada, index=False)
    capsys.readouterr()  # Descarta lo que haya impreso el entrenamiento.
    assert modulo_predecir.main([str(entrada), "--modelo", str(ruta_modelo)]) == 0
    lineas = capsys.readouterr().out.splitlines()
    assert lineas[0].endswith("prediccion,probabilidad")
    assert len(lineas) == 3


@pytest.mark.filterwarnings("ignore:Found unknown categories")
@pytest.mark.parametrize(
    ("columna", "valor"),
    [("Embarked", "X"), ("Embarked", None), ("Sex", None), ("Age", None)],
)
def test_predecir_tolera_nulos_y_categorias_nuevas(
    columna: str,
    valor: str | None,
    resultado: Resultado,
    pasajeros: pd.DataFrame,
    tmp_path: Path,
) -> None:
    # Se pasa por un CSV porque ahí una columna vacía cambia de tipo.
    ruta = tmp_path / "nuevos.csv"
    pasajeros.assign(**{columna: valor}).to_csv(ruta, index=False)
    predichos = modulo_predecir.predecir(resultado.pipeline, leer_csv(ruta))
    assert predichos["prediccion"].isin([0, 1]).all()


def test_predecir_informa_columnas_faltantes(
    ruta_modelo: Path,
    pasajeros: pd.DataFrame,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    entrada = tmp_path / "nuevos.csv"
    pasajeros.drop(columns=["Sex", "Fare"]).to_csv(entrada, index=False)
    assert modulo_predecir.main([str(entrada), "--modelo", str(ruta_modelo)]) == 1
    assert "faltan columnas: Fare, Sex" in capsys.readouterr().err


def test_predecir_sin_modelo_entrenado(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    codigo = modulo_predecir.main(
        ["nuevos.csv", "--modelo", str(tmp_path / "no_existe.joblib")]
    )
    assert codigo == 1
    assert "src.entrenar" in capsys.readouterr().err


# --- Validación de los datos ---


def test_valores_no_numericos(pasajeros: pd.DataFrame) -> None:
    with pytest.raises(ErrorDatos, match="Age"):
        extraer_variables(pasajeros.assign(Age="treinta"))


@pytest.mark.parametrize("contenido", ["", "Pclass,Sex\n"])
def test_csv_vacio(contenido: str, tmp_path: Path) -> None:
    ruta = tmp_path / "vacio.csv"
    ruta.write_text(contenido, encoding="utf-8")
    with pytest.raises(ErrorDatos):
        leer_csv(ruta)


def test_csv_inexistente(tmp_path: Path) -> None:
    with pytest.raises(ErrorDatos, match="no se pudo leer"):
        leer_csv(tmp_path / "no_existe.csv")


def test_objetivo_ausente(pasajeros: pd.DataFrame, tmp_path: Path) -> None:
    ruta = tmp_path / "sin_objetivo.csv"
    pasajeros.to_csv(ruta, index=False)
    with pytest.raises(ErrorDatos, match="Survived"):
        cargar_entrenamiento(ruta)
