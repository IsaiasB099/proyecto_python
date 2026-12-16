# Proyecto 08: Libreta de contactos

Libreta en consola para agregar, buscar, listar, editar y eliminar contactos (nombre, teléfono y correo). Los datos se conservan entre ejecuciones.

- Cada cambio se guarda automáticamente en `contactos.json`.
- La búsqueda acepta una parte del nombre y no distingue mayúsculas, pero sí tildes.
- No puede haber dos contactos con el mismo nombre ("ana" y "Ana" son el mismo).
- El teléfono y el correo son opcionales y no se valida su formato.
- Si `contactos.json` está dañado, el programa avisa y termina sin modificarlo.

## Instalación

Python 3.11 o superior. No usa dependencias externas, así que no hay nada que instalar.

## Cómo correrlo

```bash
cd proyecto-08
python3 main.py
```

## Archivos

- `main.py`: menú y operaciones sobre los contactos.
- `almacenamiento.py`: carga y guardado del JSON.
- `contactos.json`: los datos. Se genera solo y no se sube al repositorio.
