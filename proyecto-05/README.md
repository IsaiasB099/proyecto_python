# Proyecto 05: Lista de tareas

Lista de tareas (to-do) en consola, con un menú para:

- agregar tareas con título;
- ver todas, solo las pendientes o solo las completadas;
- marcar una tarea como completada;
- eliminar una tarea.

Cada tarea conserva su número en las vistas filtradas, así que el número que ves siempre sirve para completarla o eliminarla. Al eliminar una, las siguientes se renumeran.

Las tareas se guardan solo en memoria: se pierden al cerrar el programa.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-05
python3 main.py
```

## Archivos

- `tareas.py`: funciones para agregar, listar, completar y eliminar.
- `main.py`: menú, entrada del usuario y mensajes.
