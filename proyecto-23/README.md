# Proyecto 23: Acortador de URLs

Aplicación web con cuentas de usuario. Cada persona crea enlaces cortos, los edita, los borra y ve cuántas visitas tuvo cada uno.

## Instalación

Python 3.11 o superior.

```bash
cd proyecto-23
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Cómo correrlo

```bash
python run.py
```

Abrí <http://127.0.0.1:5000>, creá una cuenta y acortá una URL.

La base de datos se crea sola en `instance/acortador.db`. Para empezar de cero, borrá ese archivo.

## Configuración

| Variable | Para qué sirve | Por defecto |
|---|---|---|
| `SECRET_KEY` | Firma las sesiones | Una clave solo para desarrollo |
| `DATABASE_URL` | Base de datos | `sqlite:///acortador.db` |

Si la app se publica, hay que definir una `SECRET_KEY` propia. Se genera con:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

También hace falta HTTPS y un servidor de producción: `python run.py` es solo para desarrollo.

## Rutas

| Ruta | Acceso | Qué hace |
|---|---|---|
| `/registro`, `/login`, `/logout` | Pública | Cuentas y sesión |
| `/enlaces` | Con sesión | Lista y crea enlaces |
| `/enlaces/<id>/editar` | Solo el dueño | Cambia la URL de destino |
| `/enlaces/<id>/borrar` | Solo el dueño | Borra el enlace |
| `/<codigo>` | Pública | Suma una visita y redirige |

## Pruebas

```bash
pytest
```

## Archivos

- `run.py`: arranque.
- `config.py`: configuración normal y de pruebas.
- `app/__init__.py`: `create_app()`.
- `app/models.py`: tablas `Usuario` y `Enlace`.
- `app/auth/`: cuentas, sesión y `login_requerido`.
- `app/enlaces/`: gestión de enlaces, códigos y redirección.
- `app/templates/`: páginas HTML.
- `tests/`: pruebas.
