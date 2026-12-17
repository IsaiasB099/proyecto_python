"""Compara modelos, evalúa el mejor y lo guarda: python -m src.entrenar."""

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd
from matplotlib.figure import Figure
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    make_scorer,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline

from src.datos import ErrorDatos, cargar_entrenamiento, separar
from src.pipeline import REFERENCIA, crear_candidatos

RAIZ = Path(__file__).resolve().parent.parent
RUTA_DATOS = RAIZ / "data" / "titanic.csv"
RUTA_MODELO = RAIZ / "modelos" / "modelo.joblib"
CARPETA_INFORMES = RAIZ / "informes"
SEMILLA = 42
PARTICIONES = 5
METRICAS = ["precision", "recall", "f1", "accuracy"]


@dataclass(frozen=True)
class Resultado:
    """Todo lo que produce un entrenamiento."""

    comparacion: pd.DataFrame  # Una fila por modelo, de mayor a menor F1.
    ganador: str
    pipeline: Pipeline
    metricas_prueba: dict[str, float]
    confusion: list[list[int]]


def comparar_modelos(
    candidatos: dict[str, Pipeline], x: pd.DataFrame, y: pd.Series, semilla: int
) -> pd.DataFrame:
    """Evalúa cada candidato con validación cruzada."""
    # Los mismos cortes para todos: las diferencias vienen del modelo.
    cortes = StratifiedKFold(PARTICIONES, shuffle=True, random_state=semilla)
    # La referencia nunca predice la clase 1; zero_division evita el aviso.
    puntajes = {
        "precision": make_scorer(precision_score, zero_division=0),
        "recall": "recall",
        "f1": "f1",
        "accuracy": "accuracy",
    }
    filas = {}
    for nombre, pipeline in candidatos.items():
        # error_score="raise": un modelo que falla no debe quedar como NaN.
        cv = cross_validate(
            pipeline, x, y, cv=cortes, scoring=puntajes, error_score="raise"
        )
        filas[nombre] = {
            metrica: cv[f"test_{metrica}"].mean() for metrica in METRICAS
        } | {"f1_desvio": cv["test_f1"].std()}
    return pd.DataFrame.from_dict(filas, orient="index").sort_values(
        "f1", ascending=False
    )


def entrenar(x: pd.DataFrame, y: pd.Series, semilla: int = SEMILLA) -> Resultado:
    """Elige el mejor modelo con entrenamiento y lo mide una vez con prueba."""
    partes = separar(x, y, semilla)
    candidatos = crear_candidatos(semilla)
    comparacion = comparar_modelos(
        candidatos, partes.x_entrenamiento, partes.y_entrenamiento, semilla
    )
    ganador = str(comparacion.drop(index=REFERENCIA)["f1"].idxmax())
    pipeline = candidatos[ganador].fit(partes.x_entrenamiento, partes.y_entrenamiento)

    # Recién acá se toca el conjunto de prueba, con todo ya decidido.
    predichos = pipeline.predict(partes.x_prueba)
    reales = partes.y_prueba
    return Resultado(
        comparacion=comparacion,
        ganador=ganador,
        pipeline=pipeline,
        metricas_prueba={
            "precision": float(precision_score(reales, predichos, zero_division=0)),
            "recall": float(recall_score(reales, predichos)),
            "f1": float(f1_score(reales, predichos)),
            "accuracy": float(accuracy_score(reales, predichos)),
        },
        confusion=confusion_matrix(reales, predichos, labels=[0, 1]).tolist(),
    )


def crear_informe(resultado: Resultado, semilla: int) -> str:
    """Redacta el informe de métricas en Markdown."""
    filas = "\n".join(
        f"| {nombre} | {fila['precision']:.3f} | {fila['recall']:.3f} "
        f"| {fila['f1']:.3f} ± {fila['f1_desvio']:.3f} | {fila['accuracy']:.3f} |"
        for nombre, fila in resultado.comparacion.iterrows()
    )
    prueba = resultado.metricas_prueba
    (vn, fp), (fn, vp) = resultado.confusion
    return f"""# Métricas

Generado por `python -m src.entrenar` con semilla {semilla}. La clase positiva es "sobrevivió".

## Comparación de modelos

Promedio de una validación cruzada de {PARTICIONES} particiones, solo con los datos de entrenamiento. En F1 se agrega el desvío estándar entre particiones.

| Modelo | Precisión | Recall | F1 | Accuracy |
|---|---|---|---|---|
{filas}

## Modelo elegido: {resultado.ganador}

Es el de mayor F1 promedio. Si la ventaja sobre otro modelo es menor que el desvío, la diferencia puede deberse al azar.

Resultado en el conjunto de prueba ({vn + fp + fn + vp} pasajeros que no intervinieron en ninguna decisión):

| Precisión | Recall | F1 | Accuracy |
|---|---|---|---|
| {prueba['precision']:.3f} | {prueba['recall']:.3f} | {prueba['f1']:.3f} | {prueba['accuracy']:.3f} |

- De los {vp + fp} pasajeros que el modelo dio por sobrevivientes, {vp} lo eran.
- De los {vp + fn} sobrevivientes reales, el modelo encontró {vp}.

![Matriz de confusión](matriz_confusion.png)
"""


def graficar_confusion(confusion: list[list[int]], ruta: Path) -> None:
    """Guarda la matriz de confusión como imagen."""
    # Figure directo, sin pyplot: no necesita una pantalla ni estado global.
    figura = Figure(figsize=(5, 4.4), layout="constrained")
    ejes = figura.subplots()
    maximo = max(max(fila) for fila in confusion)
    ejes.pcolormesh(
        confusion, cmap="Blues", vmin=0, vmax=maximo, edgecolors="white", linewidth=2
    )
    for i, fila in enumerate(confusion):
        for j, cantidad in enumerate(fila):
            ejes.text(
                j + 0.5,
                i + 0.5,
                str(cantidad),
                ha="center",
                va="center",
                fontsize=18,
                color="white" if cantidad > maximo * 0.6 else "#222222",
            )
    etiquetas = ["No sobrevivió", "Sobrevivió"]
    ejes.set_xticks([0.5, 1.5], etiquetas)
    ejes.set_yticks([0.5, 1.5], etiquetas, rotation=90, va="center")
    ejes.invert_yaxis()
    ejes.set_aspect("equal")
    ejes.set(xlabel="Predicción", ylabel="Realidad")
    ejes.set_title("Pasajeros del conjunto de prueba", fontsize=12)
    ejes.tick_params(length=0)
    ejes.spines[:].set_visible(False)
    figura.savefig(ruta, dpi=150)


def crear_parser() -> argparse.ArgumentParser:
    """Define los argumentos del comando."""
    parser = argparse.ArgumentParser(
        prog="python -m src.entrenar", description="Entrena y compara los modelos"
    )
    parser.add_argument("--datos", type=Path, default=RUTA_DATOS)
    parser.add_argument("--modelo", type=Path, default=RUTA_MODELO)
    parser.add_argument("--informes", type=Path, default=CARPETA_INFORMES)
    parser.add_argument("--semilla", type=int, default=SEMILLA)
    return parser


def main(argumentos: Sequence[str] | None = None) -> int:
    """Punto de entrada del entrenamiento."""
    args = crear_parser().parse_args(argumentos)
    try:
        x, y = cargar_entrenamiento(args.datos)
    except ErrorDatos as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    resultado = entrenar(x, y, args.semilla)

    args.modelo.parent.mkdir(parents=True, exist_ok=True)
    args.informes.mkdir(parents=True, exist_ok=True)
    joblib.dump(resultado.pipeline, args.modelo)
    informe = args.informes / "metricas.md"
    informe.write_text(crear_informe(resultado, args.semilla), encoding="utf-8")
    graficar_confusion(resultado.confusion, args.informes / "matriz_confusion.png")

    print(resultado.comparacion.round(3).to_string())
    print(f"\nModelo elegido: {resultado.ganador}")
    print(f"F1 en prueba: {resultado.metricas_prueba['f1']:.3f}")
    print(f"Modelo guardado en {args.modelo}\nInforme guardado en {informe}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
