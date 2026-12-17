"""Acortador de URLs: creación de la aplicación."""

from flask import Flask, redirect, url_for
from flask_wtf.csrf import CSRFProtect
from werkzeug.wrappers import Response

from app.models import db
from config import Config

csrf = CSRFProtect()


def create_app(config: type[Config] = Config) -> Flask:
    """Arma una app nueva con la configuración indicada.

    Es una función y no una variable global para que cada prueba pueda tener
    su propia app, con su propia base.
    """
    app = Flask(__name__)
    app.config.from_object(config)

    db.init_app(app)
    # Protege todos los POST, incluso los que no usan una clase de formulario.
    csrf.init_app(app)

    # Se importan acá porque los blueprints también importan desde `app`:
    # arriba del archivo habría un import circular.
    from app.auth.routes import bp as auth_bp
    from app.enlaces.routes import bp as enlaces_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(enlaces_bp)

    @app.get("/")
    def inicio() -> Response:
        """Manda al listado, que a su vez pide login si hace falta."""
        return redirect(url_for("enlaces.listar"))

    with app.app_context():
        db.create_all()

    return app
