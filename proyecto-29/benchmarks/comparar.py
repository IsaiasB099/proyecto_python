"""Compara las tres versiones contra el sitio real y escribe informe.md.

Uso, desde la carpeta del proyecto: python -m benchmarks.comparar
"""

import argparse
import platform
import statistics
import tempfile
import time
from datetime import date
from pathlib import Path

from etl.__main__ import MODOS, entero_positivo
from etl.extraer import Config
from etl.registro import configurar_logging

RUTA_INFORME = Path(__file__).with_name("informe.md")


def medir(repeticiones: int, config: Config) -> dict[str, list[float]]:
    """Devuelve los tiempos, en segundos, de cada versión."""
    tiempos: dict[str, list[float]] = {modo: [] for modo in MODOS}
    # Se alternan las versiones en cada ronda: si la red se pone lenta un
    # rato, perjudica a todas y no solo a la que estaba midiéndose.
    for _ in range(repeticiones):
        for modo, ejecutar in MODOS.items():
            with tempfile.TemporaryDirectory() as carpeta:
                inicio = time.perf_counter()
                resumen = ejecutar(Path(carpeta) / "etl.db", config)
                segundos = time.perf_counter() - inicio
            # Una corrida con fallos hizo menos trabajo (o esperó un timeout):
            # su tiempo no es comparable.
            if resumen.fallos:
                raise SystemExit(f"{modo} tuvo fallos; volvé a medir más tarde")
            tiempos[modo].append(segundos)
            print(f"{modo}: {segundos:.2f} s")
    return tiempos


def redactar(tiempos: dict[str, list[float]], config: Config) -> str:
    """Arma el informe en Markdown."""
    # Mediana: una corrida con un pico de red no distorsiona el resultado.
    medianas = {modo: statistics.median(valores) for modo, valores in tiempos.items()}
    referencia = medianas["secuencial"]
    repeticiones = len(tiempos["secuencial"])
    lineas = [
        "# Comparación de tiempos",
        "",
        f"Medido el {date.today().isoformat()} con Python "
        f"{platform.python_version()} contra quotes.toscrape.com: "
        f"{config.paginas} páginas y las fichas de sus autores, "
        f"{repeticiones} repeticiones por versión y hasta {config.concurrencia} "
        "peticiones simultáneas en las concurrentes.",
        "",
        "| Versión | Mediana (s) | Mínimo (s) | Máximo (s) | Aceleración |",
        "|---|---:|---:|---:|---:|",
    ]
    for modo, valores in tiempos.items():
        lineas.append(
            f"| {modo} | {medianas[modo]:.2f} | {min(valores):.2f} "
            f"| {max(valores):.2f} | {referencia / medianas[modo]:.1f}x |"
        )
    lineas += [
        "",
        "La aceleración es la mediana secuencial dividida por la de cada versión. "
        "Los tiempos dependen de la red y cambian en cada medición.",
        "",
    ]
    return "\n".join(lineas)


def main() -> None:
    """Mide y guarda el informe."""
    parser = argparse.ArgumentParser(description="Compara las tres versiones")
    parser.add_argument("--repeticiones", type=entero_positivo, default=3)
    args = parser.parse_args()

    configurar_logging()
    config = Config()
    informe = redactar(medir(args.repeticiones, config), config)
    RUTA_INFORME.write_text(informe, encoding="utf-8")
    print(f"\n{informe}\nInforme guardado en {RUTA_INFORME}")


if __name__ == "__main__":
    main()
