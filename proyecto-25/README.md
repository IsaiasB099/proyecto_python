# Proyecto 25: Motor de búsqueda TF-IDF

Indexa los archivos `.txt` de una carpeta y devuelve los más relevantes para una consulta, ordenados por similitud coseno. No usa librerías externas, salvo pytest para las pruebas.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-25
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Uso

```bash
python -m buscador.cli indexar corpus
python -m buscador.cli buscar "energía del sol" -k 3
```

```
1. energia_solar.txt  (0.403)
2. ciclismo.txt  (0.148)
3. huerta.txt  (0.113)
```

El índice se guarda en `indice.json`; con `--indice RUTA` se usa otro archivo. Si cambian los documentos, hay que volver a indexar.

## Cómo funciona

1. **Normalización:** minúsculas, sin tildes (la ñ se conserva), separación en palabras y descarte de stopwords. Se aplica igual a documentos y consultas.
2. **Índice invertido:** para cada término, en qué documentos aparece y cuántas veces.
3. **Pesos:** `tf = 1 + ln(frecuencia)` e `idf = ln((1 + N) / (1 + df)) + 1`, donde `N` es el total de documentos y `df` en cuántos aparece el término.
4. **Ranking:** coseno entre el vector de la consulta y el de cada documento que comparte algún término con ella.

## Limitaciones

- Busca palabras exactas: `jugador` no encuentra `jugadores`.
- Los términos de la consulta que no están en ningún documento se ignoran.
- Los archivos que no son UTF-8 se leen como Latin-1.

## Pruebas

```bash
pytest
```

## Profiling

```bash
python -m cProfile -s tottime -m buscador.cli indexar corpus
```

Con 1000 documentos generados de 500 palabras, indexar tardó cerca de 1 s (1,5 s con el profiler activo). Alrededor de la mitad se va en procesar texto; calcular las normas lleva un 17 % y guardar el JSON, un 7 %. Para acelerar la indexación habría que empezar por `texto.py`.

## Archivos

- `buscador/texto.py`: normalización.
- `buscador/indice.py`: índice invertido, guardado y carga.
- `buscador/ranking.py`: TF-IDF y coseno.
- `buscador/cli.py`: comandos.
- `corpus/`: 12 textos de ejemplo.
- `tests/`: pruebas, con puntajes calculados a mano.
