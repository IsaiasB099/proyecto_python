# Proyecto 17: Web scraper de catálogo

Recorre las 50 páginas de [books.toscrape.com](https://books.toscrape.com), un sitio hecho para practicar, y guarda título, precio, valoración y disponibilidad de cada libro en un CSV.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-17
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python main.py
```

Tarda alrededor de un minuto, por la pausa de 1 segundo entre peticiones. Cada corrida reemplaza `data/salida.csv`.

| Columna | Contenido |
|---|---|
| `titulo` | Título completo |
| `precio` | Precio en libras |
| `valoracion` | Estrellas, de 1 a 5 |
| `disponibilidad` | Texto del sitio, por ejemplo `In stock` |
| `url` | Ficha del libro; identifica a cada uno |

## Comportamiento

- **`robots.txt`:** se consulta antes de empezar. Si no existe, se interpreta como permitido; si no se puede consultar, el programa termina.
- **Reintentos:** hasta 3 intentos ante timeouts, errores de conexión, 429 y 5xx, con espera creciente. Un 404 no se reintenta.
- **Páginas caídas:** se registran, se omiten y aparecen en el resumen final. Solo la primera es imprescindible, porque indica cuántas hay.
- **Duplicados:** se detectan por URL, porque dos libros distintos pueden tener el mismo título.

## Pruebas

```bash
pytest
```

No usan internet: el parser se prueba con una página real guardada y el resto con un servidor simulado.

## Archivos

- `main.py`: recorre el catálogo y guarda el CSV.
- `scraper/cliente.py`: peticiones, pausas, reintentos y `robots.txt`.
- `scraper/parser.py`: extrae los datos del HTML.
- `tests/`: pruebas y página de ejemplo.
