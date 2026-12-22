from datetime import datetime, timezone

from flask_login import UserMixin

from .extensions import db, login_manager

ROLES = ("paciente", "medico", "admin")


class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usuario = db.Column(db.String(30), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(60), nullable=False)
    rol = db.Column(db.String(10), nullable=False)
    clave_hash = db.Column(db.String(255), nullable=False)
    activo = db.Column(db.Boolean, nullable=False, default=True)
    creado = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    @property
    def is_active(self):  # Flask-Login: una cuenta desactivada no puede iniciar sesión
        return self.activo


class Cita(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False, index=True)
    medico_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False, index=True)
    fecha_hora = db.Column(db.DateTime, nullable=False)
    motivo = db.Column(db.String(200), nullable=False)
    estado = db.Column(db.String(12), nullable=False, default="programada")
    nota = db.Column(db.String(500))

    paciente = db.relationship("Usuario", foreign_keys=[paciente_id])
    medico = db.relationship("Usuario", foreign_keys=[medico_id])


@login_manager.user_loader
def cargar_usuario(user_id):
    return db.session.get(Usuario, int(user_id))
