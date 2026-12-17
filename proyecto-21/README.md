# Proyecto 21: API REST con FastAPI

API para administrar tareas con usuarios y etiquetas. Guarda los datos en SQLite mediante SQLAlchemy.

No tiene login: cualquiera que llegue a la API puede leer y cambiar todo. Es para uso local, no para publicarla.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-21
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrla

```bash
uvicorn app.main:app --reload
```

Después abrí <http://127.0.0.1:8000/docs>, donde se puede probar cada ruta desde el navegador. La base `tareas.db` se crea sola en esta carpeta; para empezar de cero, detené el servidor y borrala.

## Rutas

| Ruta | Métodos |
|---|---|
| `/usuarios` | `GET`, `POST` |
| `/usuarios/{id}` | `GET`, `PATCH`, `DELETE` |
| `/tareas` | `GET`, `POST` |
| `/tareas/{id}` | `GET`, `PATCH`, `DELETE` |

```bash
curl -X POST localhost:8000/usuarios -H 'Content-Type: application/json' \
  -d '{"nombre": "Ana", "email": "ana@ejemplo.com"}'

curl -X POST localhost:8000/tareas -H 'Content-Type: application/json' \
  -d '{"titulo": "Estudiar", "usuario_id": 1, "etiquetas": ["facultad"]}'
```

- `PATCH` cambia solo los campos enviados. Si se manda `etiquetas`, reemplaza la lista entera.
- Las etiquetas nuevas se crean solas y se guardan en minúsculas.

### Parámetros de `GET /tareas`

| Parámetro | Valores |
|---|---|
| `page` | Desde 1 (por defecto, 1) |
| `limit` | De 1 a 100 (por defecto, 10) |
| `estado` | `pendiente`, `en_progreso`, `hecha` |
| `usuario_id` | Id del dueño |
| `etiqueta` | Nombre de la etiqueta |
| `orden` | `creada_en`, `prioridad`, `titulo`; con `-` adelante es descendente |

Ejemplo: `/tareas?page=2&limit=10&estado=pendiente&orden=-prioridad`. `GET /usuarios` acepta `page` y `limit`.

### Códigos de respuesta

| Código | Cuándo |
|---|---|
| 200 / 201 / 204 | Consulta o cambio / creación / borrado |
| 404 | El usuario o la tarea no existe |
| 409 | Email repetido, o borrar un usuario que tiene tareas |
| 422 | Datos o parámetros inválidos |

## Pruebas

```bash
pytest
```

Cada prueba usa una base nueva en memoria, así que `tareas.db` no se toca. Con versiones recientes de Starlette aparece un aviso de que `httpx` quedó obsoleto para `TestClient`; no afecta los resultados.

## Archivos

- `app/main.py`: arma la aplicación y traduce los errores a HTTP.
- `app/routers/`: rutas de usuarios y tareas.
- `app/schemas.py`: validación de lo que entra y forma de lo que sale.
- `app/crud.py`: consultas y cambios en la base.
- `app/models.py`: tablas.
- `app/database.py`: conexión y sesión.
- `tests/`: pruebas.
