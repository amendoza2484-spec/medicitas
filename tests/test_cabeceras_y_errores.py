import secrets

import pytest

from app import create_app

ESPERADAS = ("content-security-policy", "x-content-type-options", "x-frame-options",
             "strict-transport-security", "referrer-policy")


def test_health_y_cabeceras_de_seguridad(app):
    r = app.test_client().get("/health")
    assert r.status_code == 200 and r.get_json() == {"status": "ok"}
    for cabecera in ESPERADAS:
        assert cabecera in r.headers


def test_errores_sin_detalles_internos(app):
    r = app.test_client().get("/ruta-que-no-existe")
    assert r.status_code == 404
    texto = r.get_data(as_text=True)
    assert "Traceback" not in texto and "werkzeug" not in texto.lower()


def test_metodo_no_permitido_es_generico(app):
    assert app.test_client().delete("/login").status_code == 405


def test_xss_se_escapa_en_la_vista(app, cita_de_paciente1):
    from app.extensions import db
    from app.models import Cita
    with app.app_context():
        db.session.get(Cita, cita_de_paciente1).motivo = "<script>alert(1)</script>"
        db.session.commit()
    from tests.conftest import entrar
    html = entrar(app, "paciente1").get(f"/citas/{cita_de_paciente1}").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html
    assert "&lt;script&gt;" in html


def test_sin_secret_key_la_app_no_arranca(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    from app.config import Config
    monkeypatch.setattr(Config, "SECRET_KEY", None)
    with pytest.raises(RuntimeError):
        create_app({"SQLALCHEMY_DATABASE_URI": "sqlite://"})


def test_datos_demo_solo_con_variables_de_entorno(monkeypatch, tmp_path):
    from app.models import Usuario
    monkeypatch.setenv("ADMIN_PASSWORD", "Aa1-" + secrets.token_hex(8))
    monkeypatch.setenv("MEDICO_PASSWORD", "Mm1-" + secrets.token_hex(8))
    monkeypatch.setenv("PACIENTE_PASSWORD", "corta")  # menos de 12: no se crea
    app = create_app({"TESTING": True, "SECRET_KEY": "x", "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path/'d.db'}"})
    with app.app_context():
        assert Usuario.query.filter_by(usuario="admin").count() == 1
        assert Usuario.query.filter_by(rol="medico").count() == 2
        assert Usuario.query.filter_by(rol="paciente").count() == 0
