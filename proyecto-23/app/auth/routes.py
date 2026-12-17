"""Rutas de cuentas y control de acceso."""

from collections.abc import Callable
from functools import wraps
from typing import Any

from flask import Blueprint, flash, g, redirect, render_template, session, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
from werkzeug.wrappers import Response

from app.auth.forms import LoginForm, RegistroForm
from app.models import Usuario, db

bp = Blueprint("auth", __name__)


@bp.before_app_request
def cargar_usuario() -> None:
    """Deja en `g.usuario` a quien tiene la sesión abierta, o None."""
    usuario_id = session.get("usuario_id")
    g.usuario = db.session.get(Usuario, usuario_id) if usuario_id else None


def login_requerido(vista: Callable[..., Any]) -> Callable[..., Any]:
    """Decorador: manda al login a quien no inició sesión."""

    @wraps(vista)
    def envoltura(*args: Any, **kwargs: Any) -> Any:
        if g.usuario is None:
            flash("Iniciá sesión para continuar.")
            return redirect(url_for("auth.login"))
        return vista(*args, **kwargs)

    return envoltura


def _abrir_sesion(usuario: Usuario) -> Response:
    """Inicia la sesión y va al listado."""
    # Se vacía primero para no heredar datos de una sesión anterior.
    session.clear()
    session["usuario_id"] = usuario.id
    return redirect(url_for("enlaces.listar"))


@bp.route("/registro", methods=["GET", "POST"])
def registro() -> str | Response:
    """Crea una cuenta y la deja con la sesión iniciada."""
    form = RegistroForm()
    if form.validate_on_submit():
        usuario = Usuario(nombre=form.nombre.data)
        usuario.fijar_password(form.password.data)
        db.session.add(usuario)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            form.nombre.errors = ["Ese usuario ya existe."]
        else:
            return _abrir_sesion(usuario)
    return render_template("login.html", form=form, titulo="Crear cuenta")


@bp.route("/login", methods=["GET", "POST"])
def login() -> str | Response:
    """Inicia sesión."""
    form = LoginForm()
    if form.validate_on_submit():
        usuario = db.session.scalar(
            select(Usuario).where(Usuario.nombre == form.nombre.data)
        )
        if usuario is None:
            # Se calcula un hash igual: si se respondiera al instante, el
            # tiempo de respuesta delataría qué usuarios existen.
            generate_password_hash(form.password.data)
        elif usuario.verificar_password(form.password.data):
            return _abrir_sesion(usuario)
        # El mensaje no aclara cuál de los dos datos falló, por lo mismo.
        flash("Usuario o contraseña incorrectos.")
    return render_template("login.html", form=form, titulo="Iniciar sesión")


@bp.post("/logout")
def logout() -> Response:
    """Cierra la sesión. Es POST para que un enlace ajeno no pueda hacerlo."""
    session.clear()
    return redirect(url_for("auth.login"))
