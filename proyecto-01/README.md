# Proyecto 01: Calculadora de consola

Pide dos números y una operación (`+`, `-`, `*`, `/`) y muestra el resultado.
Repite hasta que escribas `salir`.

- Si escribís algo que no es un número, te lo vuelve a pedir.
- Si dividís entre cero, avisa con un mensaje y sigue funcionando.

## Requisitos

Python 3.11 o superior. No usa dependencias externas.

## Cómo correrlo

```bash
cd proyecto-01
python3 main.py
```

## Archivos

- `main.py`: bucle principal e interacción con el usuario.
- `operaciones.py`: funciones `sumar`, `restar`, `multiplicar` y `dividir` (sin `input` ni `print`).
