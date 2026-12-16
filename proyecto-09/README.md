# Proyecto 09: Analizador de texto

Lee un archivo `.txt` en español e informa la cantidad de líneas, de palabras y de palabras únicas, la longitud media de palabra y las 10 palabras más frecuentes.

- No distingue mayúsculas e ignora la puntuación: "Hola, hola." cuenta `hola` dos veces.
- Las stopwords ("el", "de", "que"...) solo se excluyen de las 10 más frecuentes. Los demás datos cuentan todas las palabras.
- Las tildes importan: "el" y "él" son palabras distintas.
- Los números cuentan como palabras y las líneas vacías cuentan como líneas.
- El archivo tiene que estar en UTF-8.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-09
python3 main.py ejemplo.txt
```

Sin argumento, el programa pide la ruta.

## Archivos

- `main.py`: lectura del archivo, manejo de errores e informe.
- `analisis.py`: limpieza, conteo y estadísticas.
- `stopwords_es.txt`: palabras que se ignoran en las más frecuentes. Se puede editar.
- `ejemplo.txt`: texto corto para probar.
