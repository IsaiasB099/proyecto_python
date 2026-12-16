# Proyecto 18: Pomodoro con Tkinter

Temporizador de ventana que alterna trabajo (25 min) y descanso (5 min), con un descanso largo (15 min) cada 4 ciclos. Guarda las sesiones de trabajo completadas en un CSV.

## Instalación

Python 3.11 o superior, con tkinter. En Ubuntu se instala aparte:

```bash
sudo apt install python3-tk
```

El programa no necesita nada más. El entorno virtual solo hace falta para las pruebas:

```bash
cd proyecto-18
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python3 main.py
```

## Comportamiento

- **Cambio de fase:** la siguiente arranca sola.
- **Pausar:** conserva el tiempo restante. El botón Iniciar pasa a decir Reanudar.
- **Reiniciar:** vuelve al primer trabajo, con cero ciclos.
- **Duraciones:** de 1 a 180 minutos, editables solo con el temporizador detenido. Se aplican al tocar Iniciar y no se conservan al cerrar.

Cada trabajo completado agrega una fila a `data/sesiones.csv`, que no se sube a git:

| Columna | Contenido |
|---|---|
| `inicio` | Fecha y hora en que empezó |
| `fin` | Fecha y hora en que terminó, pausas incluidas |
| `minutos` | Duración configurada, sin contar pausas |

## Pruebas

```bash
pytest
```

Usan un reloj falso, así que no esperan ni abren ventanas.

## Archivos

- `main.py`: abre la ventana.
- `pomodoro/logica.py`: estados, fases y cuenta regresiva, sin tkinter.
- `pomodoro/ventana.py`: interfaz.
- `pomodoro/registro.py`: guarda las sesiones.
- `tests/`: pruebas de la lógica y del registro.
