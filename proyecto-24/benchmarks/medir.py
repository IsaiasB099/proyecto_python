"""Mide las estructuras propias y nativas, y escribe benchmarks/informe.md.

Uso, desde la carpeta del proyecto: python -m benchmarks.medir
"""

import heapq
import platform
import random
import timeit
from collections import deque
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

from estructuras import (
    ArbolBinarioBusqueda,
    Cola,
    Heap,
    ListaEnlazada,
    Pila,
    TablaHash,
)

RUTA_INFORME = Path(__file__).with_name("informe.md")
TAMANOS = (1_000, 10_000)
# Duplicar el tamaño deja ver el crecimiento: si el tiempo también se duplica
# es lineal; si se cuadruplica, cuadrático.
TAMANOS_BST = (500, 1_000, 2_000, 4_000)
BUSQUEDAS = 200
REPETICIONES = 5

Accion = Callable[[], object]


def medir(accion: Accion) -> float:
    """Devuelve el mejor tiempo, en milisegundos."""
    # Se toma el mínimo y no el promedio: lo que se suma por encima es ruido
    # de otros procesos, no costo del código.
    return min(timeit.repeat(accion, number=1, repeat=REPETICIONES)) * 1000


def buscar(contenedor: Any, valores: Iterable[int]) -> None:
    """Hace una búsqueda con `in` por cada valor."""
    for valor in valores:
        valor in contenedor


def indexar(secuencia: Any, indices: Iterable[int]) -> None:
    """Lee una posición por cada índice."""
    for indice in indices:
        secuencia[indice]


def agregar_list(datos: list[int]) -> list[int]:
    """Llena una list de a un elemento."""
    lista: list[int] = []
    for valor in datos:
        lista.append(valor)
    return lista


def al_inicio_propia(datos: list[int]) -> None:
    """Agrega cada valor al principio de una ListaEnlazada."""
    lista: ListaEnlazada[int] = ListaEnlazada()
    for valor in datos:
        lista.agregar_inicio(valor)


def al_inicio_list(datos: list[int]) -> None:
    """Agrega cada valor al principio de una list."""
    lista: list[int] = []
    for valor in datos:
        lista.insert(0, valor)


def usar_pila(datos: list[int]) -> None:
    """Apila todo y después desapila todo."""
    pila = Pila(datos)
    while pila:
        pila.desapilar()


def usar_pila_list(datos: list[int]) -> None:
    """Lo mismo que usar_pila, con list."""
    pila = agregar_list(datos)
    while pila:
        pila.pop()


def usar_cola(datos: list[int]) -> None:
    """Encola todo y después desencola todo."""
    cola = Cola(datos)
    while cola:
        cola.desencolar()


def usar_cola_deque(datos: list[int]) -> None:
    """Lo mismo que usar_cola, con deque."""
    cola: deque[int] = deque()
    for valor in datos:
        cola.append(valor)
    while cola:
        cola.popleft()


def llenar_tabla(datos: list[int]) -> TablaHash[int, int]:
    """Inserta cada valor como clave de una TablaHash."""
    tabla: TablaHash[int, int] = TablaHash()
    for valor in datos:
        tabla[valor] = valor
    return tabla


def llenar_dict(datos: list[int]) -> dict[int, int]:
    """Inserta cada valor como clave de un dict."""
    tabla: dict[int, int] = {}
    for valor in datos:
        tabla[valor] = valor
    return tabla


def usar_heap(datos: list[int]) -> None:
    """Inserta todo y extrae todo en orden."""
    heap: Heap[int] = Heap()
    for valor in datos:
        heap.insertar(valor)
    while heap:
        heap.extraer_minimo()


def usar_heapq(datos: list[int]) -> None:
    """Lo mismo que usar_heap, con heapq."""
    heap: list[int] = []
    for valor in datos:
        heapq.heappush(heap, valor)
    while heap:
        heapq.heappop(heap)


def heapify(datos: list[int]) -> None:
    """Construye un heap nativo sobre una copia."""
    heapq.heapify(datos.copy())


def comparaciones(n: int) -> list[tuple[str, str, Accion, Accion]]:
    """Arma las filas: operación, nativa, acción propia y acción nativa."""
    azar = random.Random(n)
    datos = azar.sample(range(n), n)
    buscados = azar.sample(range(n), BUSQUEDAS)

    # Se crean fuera de las acciones para no medir también su construcción.
    enlazada, lista = ListaEnlazada(datos), list(datos)
    arbol, conjunto = ArbolBinarioBusqueda(datos), set(datos)
    tabla, diccionario = llenar_tabla(datos), llenar_dict(datos)

    return [
        ("Lista: agregar n al final", "`list`",
         lambda: ListaEnlazada(datos), lambda: agregar_list(datos)),
        ("Lista: agregar n al inicio", "`list`",
         lambda: al_inicio_propia(datos), lambda: al_inicio_list(datos)),
        (f"Lista: leer {BUSQUEDAS} posiciones", "`list`",
         lambda: indexar(enlazada, buscados), lambda: indexar(lista, buscados)),
        (f"Lista: {BUSQUEDAS} búsquedas con `in`", "`list`",
         lambda: buscar(enlazada, buscados), lambda: buscar(lista, buscados)),
        ("Pila: apilar y desapilar n", "`list`",
         lambda: usar_pila(datos), lambda: usar_pila_list(datos)),
        ("Cola: encolar y desencolar n", "`deque`",
         lambda: usar_cola(datos), lambda: usar_cola_deque(datos)),
        ("BST: insertar n y recorrer en orden", "`set` + `sorted`",
         lambda: list(ArbolBinarioBusqueda(datos)),
         lambda: sorted(set(datos))),
        (f"BST: {BUSQUEDAS} búsquedas con `in`", "`set`",
         lambda: buscar(arbol, buscados), lambda: buscar(conjunto, buscados)),
        ("Tabla hash: insertar n", "`dict`",
         lambda: llenar_tabla(datos), lambda: llenar_dict(datos)),
        (f"Tabla hash: {BUSQUEDAS} búsquedas con `in`", "`dict`",
         lambda: buscar(tabla, buscados), lambda: buscar(diccionario, buscados)),
        ("Heap: insertar y extraer n", "`heapq`",
         lambda: usar_heap(datos), lambda: usar_heapq(datos)),
        ("Heap: construir con n valores", "`heapq`",
         lambda: Heap(datos), lambda: heapify(datos)),
    ]


def tabla_comparativa(n: int) -> list[str]:
    """Devuelve las líneas Markdown de la comparación para un tamaño."""
    lineas = [
        f"### n = {n}",
        "",
        "| Operación | Nativa | Propia (ms) | Nativa (ms) | Propia / nativa |",
        "|---|---|---:|---:|---:|",
    ]
    for operacion, nativa, accion_propia, accion_nativa in comparaciones(n):
        propio, nativo = medir(accion_propia), medir(accion_nativa)
        lineas.append(
            f"| {operacion} | {nativa} | {propio:.3f} | {nativo:.3f} "
            f"| {propio / nativo:.1f}x |"
        )
    return [*lineas, ""]


def tabla_bst() -> list[str]:
    """Compara el BST con los mismos datos desordenados y ordenados."""
    lineas = [
        "| n | Datos | Altura | Insertar n (ms) "
        f"| {BUSQUEDAS} búsquedas (ms) |",
        "|---:|---|---:|---:|---:|",
    ]
    for n in TAMANOS_BST:
        azar = random.Random(n)
        buscados = azar.sample(range(n), BUSQUEDAS)
        casos = {
            "Aleatorios": azar.sample(range(n), n),
            "Ordenados": list(range(n)),
        }
        for nombre, datos in casos.items():
            arbol = ArbolBinarioBusqueda(datos)
            insertar = medir(lambda: ArbolBinarioBusqueda(datos))
            busqueda = medir(lambda: buscar(arbol, buscados))
            lineas.append(
                f"| {n} | {nombre} | {arbol.altura()} "
                f"| {insertar:.2f} | {busqueda:.3f} |"
            )
    return [*lineas, ""]


def generar_informe() -> str:
    """Corre todas las mediciones y arma el informe en Markdown."""
    lineas = [
        "# Informe de tiempos",
        "",
        "Generado con `python -m benchmarks.medir`, "
        f"Python {platform.python_version()}. Cada tiempo es el mejor de "
        f"{REPETICIONES} corridas y cambia según la máquina.",
        "",
        "## Propias contra nativas",
        "",
        "Las nativas están escritas en C, así que casi siempre ganan. Importa "
        "más cómo crece cada tiempo al pasar de una tabla a la otra.",
        "",
    ]
    for n in TAMANOS:
        lineas += tabla_comparativa(n)
    lineas += [
        "## Degradación del BST",
        "",
        "Con datos ordenados cada valor va a la derecha del anterior: el árbol "
        "se vuelve una lista y su altura es n. Al duplicar n, insertar todo "
        "tiende a costar cuatro veces más, O(n²). Con datos aleatorios la "
        "altura crece como log n.",
        "",
        *tabla_bst(),
    ]
    return "\n".join(lineas)


def main() -> None:
    """Escribe el informe en disco."""
    print("Midiendo, puede tardar unos segundos...")
    RUTA_INFORME.write_text(generar_informe(), encoding="utf-8")
    print(f"Informe guardado en {RUTA_INFORME}")


if __name__ == "__main__":
    main()
