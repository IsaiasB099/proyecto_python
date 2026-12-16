"""Punto de entrada: carga, limpia, analiza y grafica el catálogo de Netflix."""

import sys
from pathlib import Path

from src.analisis import responder_todas
from src.graficos import generar_todos
from src.limpieza import cargar, limpiar

# Rutas relativas a este archivo, para poder correrlo desde cualquier carpeta.
RAIZ = Path(__file__).parent
CSV_ORIGINAL = RAIZ / "data" / "raw" / "netflix_titles.csv"
CSV_LIMPIO = RAIZ / "data" / "procesado" / "netflix_limpio.csv"
FIGURAS = RAIZ / "figuras"

PREGUNTAS = {
    "1_titulos_por_anio": "1. ¿Cómo creció el catálogo por año?",
    "2_paises": "2. ¿Qué países producen más títulos?",
    "3_generos": "3. ¿Qué géneros son los más comunes?",
    "4_duracion": "4. ¿Cómo cambió la duración de las películas (en minutos)?",
    "5_demora": "5. ¿Cuánto tarda una película en llegar a Netflix (en años)?",
}


def main() -> int:
    """Ejecuta el análisis completo y devuelve el código de salida."""
    try:
        original = cargar(CSV_ORIGINAL)
    except FileNotFoundError:
        print(f"No se encontró el dataset en {CSV_ORIGINAL}", file=sys.stderr)
        return 1

    limpio = limpiar(original)
    CSV_LIMPIO.parent.mkdir(parents=True, exist_ok=True)
    limpio.to_csv(CSV_LIMPIO, index=False)
    print(f"Filas originales: {len(original)} | después de limpiar: {len(limpio)}")

    tablas = responder_todas(limpio)
    for nombre, pregunta in PREGUNTAS.items():
        print(f"\n{pregunta}\n{tablas[nombre].round(1).to_string()}")

    print("\nGráficos guardados:")
    for ruta in generar_todos(tablas, FIGURAS):
        print(f"  {ruta.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
