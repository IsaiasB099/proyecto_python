"""Configuración de la aplicación."""

import os


class Config:
    """Valores para correr la app en la máquina local."""

    # Con esta clave se firman las sesiones: quien la conozca puede hacerse
    # pasar por cualquier usuario. El valor por defecto es solo para desarrollo.
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave-solo-para-desarrollo")

    # Las rutas relativas de SQLite se resuelven dentro de instance/.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///acortador.db")

    # Lax evita que otro sitio envíe la cookie en un POST: refuerza el CSRF.
    SESSION_COOKIE_SAMESITE = "Lax"


class ConfigPruebas(Config):
    """Valores para pytest: base en memoria y sin CSRF."""

    TESTING = True
    SECRET_KEY = "clave-de-pruebas"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    # Se apaga para no tener que extraer el token en cada prueba. La
    # protección se comprueba aparte, con una app que la deja encendida.
    WTF_CSRF_ENABLED = False
