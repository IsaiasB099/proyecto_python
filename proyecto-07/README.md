# Proyecto 07: Ahorcado

Juego del ahorcado en consola. El programa elige una palabra al azar y hay que adivinarla letra por letra antes de llegar a 6 errores.

- Se aceptan mayúsculas y minúsculas, incluida la `ñ`.
- Repetir una letra o escribir algo que no es una letra no suma error.
- Las palabras van sin tildes.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-07
python3 main.py
```

## Archivos

- `main.py`: carga de palabras, reglas del juego y consola.
- `dibujo.py`: etapas del dibujo, de 0 a 6 errores.
- `palabras.txt`: palabras del juego, una por línea. Se pueden agregar más, sin tildes ni espacios.
