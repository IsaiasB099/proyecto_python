# Proyecto 04: Piedra, papel o tijera

Juego de consola contra la computadora, al mejor de N rondas.

- N lo elegís al empezar y tiene que ser impar (1, 3, 5...).
- La partida termina apenas alguien consigue la mayoría: al mejor de 5, gana quien llega a 3.
- Los empates no suman puntos: la ronda se repite.
- Las jugadas se pueden escribir en mayúsculas o minúsculas.
- Al terminar podés pedir revancha, con la misma cantidad de rondas.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-04
python3 main.py
```

## Archivos

- `reglas.py`: diccionario de reglas y decisión del ganador.
- `main.py`: rondas, marcador y entrada del usuario.
