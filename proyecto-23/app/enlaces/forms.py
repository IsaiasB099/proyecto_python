"""Formularios de enlaces."""

from urllib.parse import urlsplit

from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired, Length, ValidationError


class EnlaceForm(FlaskForm):
    """Alta y edición de un enlace."""

    url = StringField(
        "URL de destino",
        filters=[lambda valor: valor.strip() if valor else valor],
        validators=[
            DataRequired("Escribí una URL."),
            Length(max=2048, message="La URL es demasiado larga."),
        ],
    )
    enviar = SubmitField("Guardar")

    def validate_url(self, campo: StringField) -> None:
        """Acepta solo direcciones web completas.

        No se usa el validador URL de WTForms porque admite cualquier esquema,
        y con `javascript:` o `file:` el enlace corto sería un riesgo.
        """
        try:
            partes = urlsplit(campo.data)
            valida = partes.scheme in {"http", "https"} and bool(partes.hostname)
        except ValueError:
            valida = False
        if not valida or any(c.isspace() for c in campo.data):
            raise ValidationError(
                "Escribí una URL completa, que empiece con http:// o https://."
            )
