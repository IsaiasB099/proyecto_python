"""Punto de entrada del Pomodoro."""

import sys
from pathlib import Path

# Relativa a este archivo, para que no dependa de la carpeta desde donde se corre.
RUTA_SESIONES = Path(__file__).parent / "data" / "sesiones.csv"


def main() -> int:
    """Abre la ventana y devuelve el código de salida."""
    # Se importa acá para poder explicar qué falta: muchas distribuciones de
    # Linux instalan Python sin tkinter.
    try:
        import tkinter as tk
    except ModuleNotFoundError:
        print("Falta tkinter. En Ubuntu: sudo apt install python3-tk", file=sys.stderr)
        return 1

    from pomodoro.logica import Temporizador
    from pomodoro.ventana import Ventana

    try:
        ventana = Ventana(Temporizador(), RUTA_SESIONES)
    except tk.TclError as error:
        print(f"No se pudo abrir la ventana: {error}", file=sys.stderr)
        return 1
    ventana.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
