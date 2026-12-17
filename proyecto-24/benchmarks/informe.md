# Informe de tiempos

Generado con `python -m benchmarks.medir`, Python 3.14.4. Cada tiempo es el mejor de 5 corridas y cambia según la máquina.

## Propias contra nativas

Las nativas están escritas en C, así que casi siempre ganan. Importa más cómo crece cada tiempo al pasar de una tabla a la otra.

### n = 1000

| Operación | Nativa | Propia (ms) | Nativa (ms) | Propia / nativa |
|---|---|---:|---:|---:|
| Lista: agregar n al final | `list` | 0.157 | 0.016 | 9.5x |
| Lista: agregar n al inicio | `list` | 0.150 | 0.108 | 1.4x |
| Lista: leer 200 posiciones | `list` | 1.507 | 0.002 | 685.0x |
| Lista: 200 búsquedas con `in` | `list` | 6.584 | 0.431 | 15.3x |
| Pila: apilar y desapilar n | `list` | 0.400 | 0.034 | 11.6x |
| Cola: encolar y desencolar n | `deque` | 0.389 | 0.039 | 9.9x |
| BST: insertar n y recorrer en orden | `set` + `sorted` | 0.705 | 0.018 | 38.9x |
| BST: 200 búsquedas con `in` | `set` | 0.090 | 0.005 | 17.2x |
| Tabla hash: insertar n | `dict` | 0.540 | 0.034 | 16.1x |
| Tabla hash: 200 búsquedas con `in` | `dict` | 0.032 | 0.006 | 5.6x |
| Heap: insertar y extraer n | `heapq` | 1.417 | 0.161 | 8.8x |
| Heap: construir con n valores | `heapq` | 0.167 | 0.021 | 8.0x |

### n = 10000

| Operación | Nativa | Propia (ms) | Nativa (ms) | Propia / nativa |
|---|---|---:|---:|---:|
| Lista: agregar n al final | `list` | 1.653 | 0.154 | 10.7x |
| Lista: agregar n al inicio | `list` | 1.586 | 9.630 | 0.2x |
| Lista: leer 200 posiciones | `list` | 17.081 | 0.002 | 7117.1x |
| Lista: 200 búsquedas con `in` | `list` | 52.093 | 5.448 | 9.6x |
| Pila: apilar y desapilar n | `list` | 4.385 | 0.311 | 14.1x |
| Cola: encolar y desencolar n | `deque` | 4.262 | 0.384 | 11.1x |
| BST: insertar n y recorrer en orden | `set` + `sorted` | 9.150 | 0.262 | 34.9x |
| BST: 200 búsquedas con `in` | `set` | 0.122 | 0.006 | 21.4x |
| Tabla hash: insertar n | `dict` | 5.665 | 0.345 | 16.4x |
| Tabla hash: 200 búsquedas con `in` | `dict` | 0.033 | 0.007 | 5.0x |
| Heap: insertar y extraer n | `heapq` | 20.410 | 2.383 | 8.6x |
| Heap: construir con n valores | `heapq` | 1.922 | 0.225 | 8.5x |

## Degradación del BST

Con datos ordenados cada valor va a la derecha del anterior: el árbol se vuelve una lista y su altura es n. Al duplicar n, insertar todo tiende a costar cuatro veces más, O(n²). Con datos aleatorios la altura crece como log n.

| n | Datos | Altura | Insertar n (ms) | 200 búsquedas (ms) |
|---:|---|---:|---:|---:|
| 500 | Aleatorios | 17 | 0.25 | 0.080 |
| 500 | Ordenados | 500 | 4.02 | 1.517 |
| 1000 | Aleatorios | 21 | 0.54 | 0.086 |
| 1000 | Ordenados | 1000 | 15.31 | 2.913 |
| 2000 | Aleatorios | 27 | 1.23 | 0.096 |
| 2000 | Ordenados | 2000 | 64.19 | 6.285 |
| 4000 | Aleatorios | 25 | 2.91 | 0.116 |
| 4000 | Ordenados | 4000 | 290.34 | 12.104 |
