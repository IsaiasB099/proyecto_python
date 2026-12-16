# Proyecto 19: Buscador de rutas en laberinto

Carga un laberinto de un archivo de texto, busca el camino más corto con BFS y con A*, dibuja ambas rutas y compara cuántas celdas exploró cada algoritmo.

## Instalación

Python 3.11 o superior. El programa no necesita nada más; el entorno virtual solo hace falta para las pruebas:

```bash
cd proyecto-19
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python3 main.py                            # usa laberintos/simple.txt
python3 main.py laberintos/sin_salida.txt  # muestra "no hay camino"
```

Después de los dibujos muestra la comparación. Con `simple.txt`:

```
Algoritmo   Longitud  Explorados
BFS               38          98
A*                38          71
```

- **Longitud:** pasos de `S` a `E`.
- **Explorados:** celdas procesadas, incluidas `S` y `E`.

Las rutas dibujadas pueden ser distintas: si hay varias igual de cortas, cada algoritmo elige una.

## Formato del laberinto

| Carácter | Significado |
|---|---|
| `#` | Pared |
| espacio | Celda libre |
| `S` | Inicio (exactamente uno) |
| `E` | Fin (exactamente uno) |

Se avanza en 4 direcciones, sin diagonales. No hace falta un borde de paredes. Las filas más cortas que la más larga se completan con pared.

## Pruebas

```bash
pytest
```

## Archivos

- `main.py`: línea de comandos y tabla comparativa.
- `laberinto/mapa.py`: carga, validación, vecinos y reconstrucción del camino.
- `laberinto/bfs.py` y `laberinto/astar.py`: los algoritmos.
- `laberinto/dibujo.py`: laberinto como texto.
- `laberintos/`: ejemplos.
- `tests/`: pruebas.
