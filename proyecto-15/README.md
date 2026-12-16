# Proyecto 15: Tres en raya con IA (minimax)

Tres en raya de consola contra una IA que nunca pierde: lo mejor que podés lograr es un empate.

## Instalación

Python 3.11 o superior. `pytest` solo hace falta para las pruebas.

```bash
cd proyecto-15
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python main.py
```

El programa pregunta quién empieza. Quien empieza juega con `X`. Las casillas libres se muestran numeradas del 1 al 9, y para jugar se escribe ese número. Ctrl+C o Ctrl+D cancelan la partida.

## Cómo piensa la IA

Minimax prueba todas las jugadas posibles hasta el final de la partida. En los turnos de la IA se queda con el puntaje más alto y en los del rival con el más bajo, porque supone que el rival también juega lo mejor posible.

- Una victoria vale más cuanto antes llega, y una derrota resta menos cuanto más tarda.
- Los puntajes ya calculados se guardan en un diccionario, porque a una misma posición se llega por distintos órdenes de jugadas.

## Pruebas

```bash
pytest
```

## Archivos

- `main.py`: punto de entrada.
- `tres_en_raya/tablero.py`: estado y reglas.
- `tres_en_raya/ia.py`: minimax.
- `tres_en_raya/interfaz.py`: entrada y salida por consola.
- `tests/`: pruebas del tablero y de la IA.
