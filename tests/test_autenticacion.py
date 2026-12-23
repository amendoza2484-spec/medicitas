import logging

from app.extensions import db
from app.models import Usuario
from tests.conftest import CLAVE, entrar, token


def test_login_correcto_y_cookie_endurecida(app):
    cliente = app.test_client()
    app.config["SESSION_COOKIE_SECURE"] = True
    r = cliente.post("/login", data={"usuario": "paciente1", "clave": CLAVE, "csrf_token": token(cliente)})
    assert r.status_code == 302
    cookie = r.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie and "Secure" in cookie


def test_clave_se_guarda_con_argon2id(app):
    with app.app_context():
        assert Usuario.query.filter_by(usuario="admin").one().clave_hash.startswith("$argon2id$")


def test_mensaje_igual_si_usuario_no_existe_o_clave_mala(app):
    c = app.test_client()
    a = c.post("/login", data={"usuario": "paciente1", "clave": "mala-mala-mala1", "csrf_token": token(c)})
    b = c.post("/login", data={"usuario": "noexiste", "clave": "mala-mala-mala1", "csrf_token": token(c)})
    assert a.status_code == b.status_code == 401
    assert "Credenciales inválidas" in a.get_data(as_text=True)
    assert "Credenciales inválidas" in b.get_data(as_text=True)


def test_limite_de_intentos_bloquea_al_sexto(app):
    c = app.test_client()
    codigos = [c.post("/login", data={"usuario": "admin", "clave": "incorrecta-123456", "csrf_token": token(c)}).status_code
               for _ in range(7)]
    assert codigos[:5] == [401] * 5
    assert 429 in codigos[5:]


def test_limite_por_cuenta_aunque_cambie_la_ip(app):
    """El ataque distribuido (una IP distinta en cada intento) contra una misma cuenta también se frena."""
    c = app.test_client()
    codigos = []
    for n in range(7):
        r = c.post("/login", data={"usuario": "paciente1", "clave": "incorrecta-123456", "csrf_token": token(c)},
                   environ_overrides={"REMOTE_ADDR": f"10.0.0.{n + 1}"})
        codigos.append(r.status_code)
    assert codigos[:5] == [401] * 5
    assert 429 in codigos[5:]


def test_login_sin_csrf_es_rechazado(app):
    r = app.test_client().post("/login", data={"usuario": "admin", "clave": CLAVE})
    assert r.status_code == 400


def test_clave_no_aparece_en_logs_y_se_limpia_el_usuario(app, caplog):
    c = app.test_client()
    with caplog.at_level(logging.INFO, logger="seguridad"):
        c.post("/login", data={"usuario": "ana\nfalsa", "clave": "SuperSecreta-999", "csrf_token": token(c)})
    assert "login_fallido" in caplog.text
    assert "SuperSecreta-999" not in caplog.text
    assert "ana\nfalsa" not in caplog.text


def test_cuenta_desactivada_no_entra(app):
    with app.app_context():
        Usuario.query.filter_by(usuario="paciente2").one().activo = False
        db.session.commit()
    c = entrar(app, "paciente2")
    assert c.get("/citas").status_code == 302  # sigue sin sesión


def test_logout_cierra_la_sesion(app):
    c = entrar(app, "paciente1")
    assert c.get("/citas").status_code == 200
    c.post("/logout", data={"csrf_token": token(c, "/registro")})
    assert c.get("/citas").status_code == 302


def test_registro_crea_siempre_paciente_aunque_envien_rol(app):
    c = app.test_client()
    r = c.post("/registro", data={"usuario": "nuevo.user", "nombre": "Nuevo", "clave": "OtraClave-12345",
                                  "confirmar": "OtraClave-12345", "rol": "admin", "csrf_token": token(c, "/registro")})
    assert r.status_code == 302
    with app.app_context():
        assert Usuario.query.filter_by(usuario="nuevo.user").one().rol == "paciente"


def test_registro_rechaza_clave_corta_y_usuario_repetido(app):
    c = app.test_client()
    corta = c.post("/registro", data={"usuario": "otro.user", "nombre": "Otro", "clave": "corta", "confirmar": "corta",
                                      "csrf_token": token(c, "/registro")})
    assert corta.status_code == 200
    repetido = c.post("/registro", data={"usuario": "admin", "nombre": "X Y", "clave": "OtraClave-12345",
                                         "confirmar": "OtraClave-12345", "csrf_token": token(c, "/registro")})
    assert repetido.status_code == 409
