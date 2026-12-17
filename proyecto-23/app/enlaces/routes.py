"""Rutas de enlaces: gestión privada y redirección pública."""

from flask import Blueprint, abort, flash, g, redirect, render_template, url_for
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from werkzeug.wrappers import Response

from app.auth.routes import login_requerido
from app.enlaces.codigos import generar_codigo
from app.enlaces.forms import EnlaceForm
from app.models import Enlace, db

bp = Blueprint("enlaces", __name__)

MAX_INTENTOS = 5


def crear_enlace(url: str, usuario_id: int) -> Enlace:
    """Guarda un enlace nuevo; si el código ya existe, prueba con otro."""
    for _ in range(MAX_INTENTOS):
        enlace = Enlace(codigo=generar_codigo(), url=url, usuario_id=usuario_id)
        db.session.add(enlace)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
        else:
            return enlace
    raise RuntimeError("No se pudo generar un código único.")


def _enlace_propio(enlace_id: int) -> Enlace:
    """Busca un enlace del usuario actual, o corta con 404.

    Da 404 también si es ajeno: un 403 confirmaría que el enlace existe.
    """
    enlace = db.session.get(Enlace, enlace_id)
    if enlace is None or enlace.usuario_id != g.usuario.id:
        abort(404)
    return enlace


@bp.route("/enlaces", methods=["GET", "POST"])
@login_requerido
def listar() -> str | Response:
    """Muestra los enlaces propios y procesa el alta."""
    form = EnlaceForm()
    if form.validate_on_submit():
        enlace = crear_enlace(form.url.data, g.usuario.id)
        flash(f"Enlace {enlace.codigo} creado.")
        # Redirigir después del POST evita crear otro enlace al recargar.
        return redirect(url_for("enlaces.listar"))

    enlaces = db.session.scalars(
        select(Enlace)
        .where(Enlace.usuario_id == g.usuario.id)
        .order_by(Enlace.id.desc())
    ).all()
    return render_template("enlaces.html", form=form, enlaces=enlaces)


@bp.route("/enlaces/<int:enlace_id>/editar", methods=["GET", "POST"])
@login_requerido
def editar(enlace_id: int) -> str | Response:
    """Cambia la URL de destino; el código y las visitas se mantienen."""
    enlace = _enlace_propio(enlace_id)
    form = EnlaceForm(obj=enlace)
    if form.validate_on_submit():
        enlace.url = form.url.data
        db.session.commit()
        flash(f"Enlace {enlace.codigo} actualizado.")
        return redirect(url_for("enlaces.listar"))
    return render_template("editar.html", form=form, enlace=enlace)


@bp.post("/enlaces/<int:enlace_id>/borrar")
@login_requerido
def borrar(enlace_id: int) -> Response:
    """Borra un enlace propio."""
    enlace = _enlace_propio(enlace_id)
    codigo = enlace.codigo
    db.session.delete(enlace)
    db.session.commit()
    flash(f"Enlace {codigo} borrado.")
    return redirect(url_for("enlaces.listar"))


@bp.get("/<codigo>")
def redirigir(codigo: str) -> Response:
    """Suma una visita y lleva a la URL de destino.

    No choca con /login o /enlaces: ante la duda, Flask prefiere la ruta fija,
    y ninguna ruta fija mide 6 caracteres como los códigos.
    """
    enlace = db.session.scalar(select(Enlace).where(Enlace.codigo == codigo))
    if enlace is None:
        abort(404)
    destino = enlace.url
    # La suma la hace la base. Con `enlace.visitas += 1`, dos visitas
    # simultáneas leerían el mismo número y se perdería una.
    db.session.execute(
        update(Enlace)
        .where(Enlace.id == enlace.id)
        .values(visitas=Enlace.visitas + 1)
    )
    db.session.commit()
    # 302 y no 301: el navegador recuerda los 301 y no volvería a pasar por acá.
    respuesta = redirect(destino, code=302)
    respuesta.headers["Cache-Control"] = "no-store"
    return respuesta
