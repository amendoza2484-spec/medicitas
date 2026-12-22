from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import (DateTimeLocalField, PasswordField, SelectField, StringField,
                     TextAreaField)
from wtforms.validators import (DataRequired, EqualTo, Length, Regexp,
                                ValidationError)

USUARIO_RE = r"^[a-z0-9_.]{3,30}$"


class LoginForm(FlaskForm):
    usuario = StringField("Usuario", validators=[DataRequired(), Length(max=30)])
    clave = PasswordField("Contraseña", validators=[DataRequired(), Length(max=128)])


class RegistroForm(FlaskForm):
    usuario = StringField("Usuario", validators=[DataRequired(), Regexp(USUARIO_RE, message="3 a 30 caracteres: minúsculas, números, punto o guion bajo")])
    nombre = StringField("Nombre", validators=[DataRequired(), Length(2, 60)])
    clave = PasswordField("Contraseña (mínimo 12 caracteres)", validators=[DataRequired(), Length(12, 128)])
    confirmar = PasswordField("Confirmar contraseña", validators=[DataRequired(), EqualTo("clave", message="Las contraseñas no coinciden")])

    def validate_clave(self, campo):
        if self.usuario.data and campo.data.lower() == self.usuario.data.lower():
            raise ValidationError("La contraseña no puede ser igual al usuario")


class NuevoMedicoForm(RegistroForm):
    pass


class CitaForm(FlaskForm):
    medico_id = SelectField("Médico", coerce=int, validators=[DataRequired()])
    fecha_hora = DateTimeLocalField("Fecha y hora", format="%Y-%m-%dT%H:%M", validators=[DataRequired()])
    motivo = StringField("Motivo", validators=[DataRequired(), Length(5, 200)])

    def validate_fecha_hora(self, campo):
        if campo.data <= datetime.now():
            raise ValidationError("La fecha debe ser futura")


class NotaForm(FlaskForm):
    nota = TextAreaField("Nota / resultado", validators=[DataRequired(), Length(3, 500)])


class AccionForm(FlaskForm):
    """Formulario vacío: solo aporta el token CSRF a botones POST (salir, cancelar...)."""
