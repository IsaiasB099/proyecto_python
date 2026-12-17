# Proyecto 24: Estructuras de datos desde cero

Seis estructuras clásicas escritas en Python puro, para entender por dentro lo que el lenguaje ofrece hecho. Todas soportan `len()`, `for` e `in`.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-24
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```python
from estructuras import ArbolBinarioBusqueda, Heap, TablaHash

arbol = ArbolBinarioBusqueda([5, 2, 8])
list(arbol)            # [2, 5, 8]

edades = TablaHash([("Ana", 30)])
edades["Luis"] = 25
"Luis" in edades       # True

heap = Heap([4, 1, 3])
heap.extraer_minimo()  # 1
```

## Complejidad

| Estructura | Equivalente nativo | Agregar | Quitar | `in` |
|---|---|---|---|---|
| `ListaEnlazada` | `list` | O(1) en los extremos | O(1) al inicio, O(n) por valor | O(n) |
| `Pila` | `list` | O(1) | O(1) | O(n) |
| `Cola` | `deque` | O(1) | O(1) | O(n) |
| `ArbolBinarioBusqueda` | `set` + `sorted` | O(log n) promedio, O(n) peor caso | Igual | Igual |
| `TablaHash` | `dict` | O(1) promedio | O(1) promedio | O(1) promedio |
| `Heap` | `heapq` | O(log n) | O(log n), solo el mínimo | O(n) |

Diferencias con las nativas:

- `TablaHash` no conserva el orden de inserción.
- `Heap` se recorre en su orden interno; para obtener los valores ordenados hay que extraerlos.
- Modificar una estructura mientras se la recorre no está soportado ni se detecta.

## Pruebas

```bash
pytest
```

## Informe de tiempos

```bash
python -m benchmarks.medir
```

Escribe [benchmarks/informe.md](benchmarks/informe.md), que incluye cómo se degrada el BST con datos ordenados.

## Archivos

- `estructuras/`: un módulo por estructura; `_tipos.py` define el tipo genérico comparable.
- `benchmarks/medir.py`: mediciones e informe.
- `tests/`: pruebas contra las estructuras nativas.
