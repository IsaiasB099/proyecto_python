"""Formularios de cuentas."""

from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, Regexp


class LoginForm(FlaskForm):
    """Inicio de sesión."""

    nombre = StringField("Usuario", validators=[DataRequired("Escribí tu usuario.")])
    password = PasswordField(
        "Contraseña", validators=[DataRequired("Escribí tu contraseña.")]
    )
    enviar = SubmitField("Entrar")


class RegistroForm(FlaskForm):
    """Creación de una cuenta."""

    nombre = StringField(
        "Usuario",
        validators=[
            DataRequired("Elegí un usuario."),
            Length(3, 30, "Debe tener entre 3 y 30 caracteres."),
            Regexp(r"^\w+$", message="Solo letras, números y guion bajo."),
        ],
    )
    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired("Elegí una contraseña."),
            # El máximo evita que alguien mande textos enormes a hashear,
            # que es una operación lenta a propósito.
            Length(8, 128, "Debe tener entre 8 y 128 caracteres."),
        ],
    )
    repetir = PasswordField(
        "Repetí la contraseña",
        validators=[EqualTo("password", "Las contraseñas no coinciden.")],
    )
    enviar = SubmitField("Crear cuenta")
