# Proyecto 10: Quiz con puntuación y pruebas

Quiz en consola con preguntas de opción múltiple y de verdadero o falso, elegidas al azar sin repetir. Al final muestra los aciertos, los errores y las preguntas para repasar, y guarda un ranking con los 5 mejores puntajes.

- Cada acierto vale 1 punto. Si hay empate, gana quien respondió menos preguntas y, si sigue, el puntaje más antiguo.
- Si se piden más preguntas de las que hay, se hacen todas.
- Una opción inválida se vuelve a pedir y no cuenta como error.
- Si se abandona con Ctrl+C, el puntaje no se guarda.
- Si `ranking.json` está dañado, se puede jugar igual, pero el programa avisa y no lo modifica.

## Instalación

Python 3.11 o superior. `pytest` solo hace falta para las pruebas.

```bash
cd proyecto-10
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python main.py
```

## Pruebas

```bash
pytest
```

## Agregar preguntas

Se agregan a `data/preguntas.json`, con uno de estos formatos:

```json
{"tipo": "multiple", "enunciado": "¿2 + 2?", "opciones": ["3", "4"], "correcta": "4"}
{"tipo": "verdadero_falso", "enunciado": "El Sol es una estrella.", "correcta": true}
```

Al correr `pytest` también se comprueba que el archivo siga siendo válido.

## Archivos

- `main.py`: conecta los módulos y maneja los errores.
- `quiz/preguntas.py`: carga, validación y selección de preguntas.
- `quiz/puntuacion.py`: cálculo del resultado y ranking.
- `quiz/interfaz.py`: entrada y salida por consola.
- `data/preguntas.json`: las preguntas.
- `data/ranking.json`: los mejores puntajes. Se genera solo y no se sube al repositorio.
- `tests/`: pruebas de la lógica.
