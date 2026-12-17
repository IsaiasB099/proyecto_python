# Proyecto 29: Pipeline ETL concurrente

Descarga las citas y los autores de [quotes.toscrape.com](https://quotes.toscrape.com), los limpia y los guarda en SQLite. El mismo pipeline está escrito de tres formas (secuencial, con hilos y con `asyncio`) para comparar cuánto tarda cada una.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-29
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```bash
python -m etl                      # asyncio, las 10 páginas
python -m etl --modo hilos
python -m etl --modo secuencial --paginas 3
```

| Opción | Por defecto | Qué hace |
|---|---|---|
| `--modo` | `asyncio` | `secuencial`, `hilos` o `asyncio` |
| `--paginas` | 10 | Páginas del listado a descargar |
| `--concurrencia` | 8 | Máximo de peticiones simultáneas |
| `--db` | `data/etl.db` | Base de destino; se crea si no existe |
| `-v` | | Registra también cada carga correcta |

El resumen sale por stdout y el log, en JSON, por stderr. Si alguna petición falla, el resto continúa y el programa termina con código 1.

## Cómo funciona

1. **Extraer**: se bajan las páginas del listado y, con los autores que aparecen, sus fichas. Son unas 60 peticiones.
2. **Transformar**: el HTML se convierte en objetos `Cita` y `Autor`.
3. **Cargar**: cada petición se guarda en su propia transacción.

| Versión | Descarga | Escritura |
|---|---|---|
| Secuencial | De a una | En el mismo bucle |
| Hilos | `ThreadPoolExecutor` | Un hilo que lee de una `Queue` |
| `asyncio` | Tareas limitadas por un `Semaphore` | Una tarea que lee de una `asyncio.Queue` |

Correrlo de nuevo no duplica nada: las claves únicas de la base reconocen lo que ya está. Las citas que el sitio elimine no se borran de la base.

## Resultados

Las versiones concurrentes ganan porque casi todo el tiempo se va en esperar a la red. Los números están en [benchmarks/informe.md](benchmarks/informe.md). Para volver a medir (unas 540 peticiones al sitio):

```bash
python -m benchmarks.comparar
```

## Pruebas

```bash
pytest
```

No usan internet: un sitio falso (`tests/sitio.py`) responde las peticiones.

## Archivos

- `etl/extraer.py`, `transformar.py`, `cargar.py`: las tres etapas, compartidas por todas las versiones.
- `etl/secuencial.py`, `con_hilos.py`, `con_asyncio.py`: las tres formas de coordinarlas.
- `etl/registro.py`: log en JSON y resumen de la ejecución.
- `benchmarks/comparar.py`: medición e informe.
