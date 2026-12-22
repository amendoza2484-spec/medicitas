import re
import secrets
from datetime import datetime, timedelta

import pytest

from app import create_app
from app.extensions import db
from app.models import Cita, Usuario
from app.seguridad import hashear

CLAVE = "Pb-" + secrets.token_hex(8)


@pytest.fixture()
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": secrets.token_hex(16),
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
        "SESSION_COOKIE_SECURE": False,  # las pruebas usan http
    })
    with app.app_context():
        for usuario, rol in [("admin", "admin"), ("medico1", "medico"), ("medico2", "medico"),
                             ("paciente1", "paciente"), ("paciente2", "paciente")]:
            db.session.add(Usuario(usuario=usuario, nombre=usuario.title(), rol=rol, clave_hash=hashear(CLAVE)))
        db.session.commit()
    yield app
    with app.app_context():
        db.session.remove()
        db.engine.dispose()


def token(cliente, ruta="/login"):
    html = cliente.get(ruta).get_data(as_text=True)
    return re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html).group(1)


def entrar(app, usuario, clave=CLAVE):
    cliente = app.test_client()
    cliente.post("/login", data={"usuario": usuario, "clave": clave, "csrf_token": token(cliente)})
    return cliente


@pytest.fixture()
def cita_de_paciente1(app):
    with app.app_context():
        p = Usuario.query.filter_by(usuario="paciente1").one()
        m = Usuario.query.filter_by(usuario="medico1").one()
        c = Cita(paciente_id=p.id, medico_id=m.id, fecha_hora=datetime.now() + timedelta(days=2), motivo="Control general")
        db.session.add(c)
        db.session.commit()
        return c.id
