"""Predice la supervivencia para un CSV nuevo: python -m src.predecir."""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

import joblib
import pandas as pd
from sklearn.pipeline import Pipeline

from src.datos import ErrorDatos, extraer_variables, leer_csv

RUTA_MODELO = Path(__file__).resolve().parent.parent / "modelos" / "modelo.joblib"


def predecir(pipeline: Pipeline, datos: pd.DataFrame) -> pd.DataFrame:
    """Agrega a los datos la predicción y la probabilidad de sobrevivir."""
    variables = extraer_variables(datos)
    return datos.assign(
        prediccion=pipeline.predict(variables),
        probabilidad=pipeline.predict_proba(variables)[:, 1].round(3),
    )


def crear_parser() -> argparse.ArgumentParser:
    """Define los argumentos del comando."""
    parser = argparse.ArgumentParser(
        prog="python -m src.predecir", description="Predice para pasajeros nuevos"
    )
    parser.add_argument("csv", type=Path, help="CSV con los pasajeros")
    parser.add_argument(
        "-o", "--salida", type=Path, help="CSV de salida (por defecto, la pantalla)"
    )
    parser.add_argument("--modelo", type=Path, default=RUTA_MODELO)
    return parser


def main(argumentos: Sequence[str] | None = None) -> int:
    """Punto de entrada de la predicción."""
    args = crear_parser().parse_args(argumentos)
    if not args.modelo.is_file():
        print(
            f"Error: no existe {args.modelo}. Entrenalo con: python -m src.entrenar",
            file=sys.stderr,
        )
        return 1
    try:
        datos = leer_csv(args.csv)
        # joblib usa pickle, que ejecuta código al cargar: solo hay que abrir
        # modelos propios o de confianza.
        resultado = predecir(joblib.load(args.modelo), datos)
        resultado.to_csv(args.salida or sys.stdout, index=False)
    except (ErrorDatos, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if args.salida:
        print(f"{len(resultado)} predicciones guardadas en {args.salida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
