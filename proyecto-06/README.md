# Proyecto 06: Generador de contraseñas seguras

Genera contraseñas en consola. Permite elegir:

- la longitud, entre 8 y 64 caracteres;
- los tipos de caracteres: mayúsculas, minúsculas, números y símbolos;
- cuántas contraseñas generar, entre 1 y 100.

Cada contraseña incluye al menos un carácter de cada tipo activado. Al apretar Enter se usa el valor que aparece entre corchetes.

Usa el módulo `secrets`, pensado para seguridad, en lugar de `random`, que es predecible.

Las contraseñas solo se muestran en pantalla: no se guardan en ningún archivo.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-06
python3 main.py
```

## Archivos

- `generador.py`: validaciones y generación de contraseñas.
- `main.py`: preguntas al usuario y mensajes.
