from datetime import datetime, timedelta

from app.extensions import db
from app.models import Cita, Usuario
from tests.conftest import entrar, token


def test_sin_sesion_redirige_al_login(app):
    for ruta in ("/citas", "/citas/nueva", "/admin/usuarios", "/citas/1"):
        assert app.test_client().get(ruta).status_code == 302


def test_paciente_no_entra_a_administracion(app):
    assert entrar(app, "paciente1").get("/admin/usuarios").status_code == 403


def test_medico_no_puede_solicitar_citas(app):
    assert entrar(app, "medico1").get("/citas/nueva").status_code == 403


def test_idor_otro_paciente_no_ve_la_cita(app, cita_de_paciente1):
    assert entrar(app, "paciente1").get(f"/citas/{cita_de_paciente1}").status_code == 200
    assert entrar(app, "paciente2").get(f"/citas/{cita_de_paciente1}").status_code == 404


def test_idor_otro_medico_no_ve_ni_escribe_nota(app, cita_de_paciente1):
    c = entrar(app, "medico2")
    assert c.get(f"/citas/{cita_de_paciente1}").status_code == 404
    r = c.post(f"/citas/{cita_de_paciente1}/nota", data={"nota": "intento ajeno", "csrf_token": token(c, "/registro")})
    assert r.status_code == 404


def test_medico_agrega_nota_y_paciente_la_ve(app, cita_de_paciente1):
    m = entrar(app, "medico1")
    r = m.post(f"/citas/{cita_de_paciente1}/nota", data={"nota": "Resultados normales", "csrf_token": token(m, "/registro")})
    assert r.status_code == 302
    assert "Resultados normales" in entrar(app, "paciente1").get(f"/citas/{cita_de_paciente1}").get_data(as_text=True)


def test_paciente_no_puede_agregar_nota(app, cita_de_paciente1):
    p = entrar(app, "paciente1")
    r = p.post(f"/citas/{cita_de_paciente1}/nota", data={"nota": "x", "csrf_token": token(p, "/registro")})
    assert r.status_code == 403


def test_listado_solo_muestra_las_propias(app, cita_de_paciente1):
    assert "Control general" in entrar(app, "paciente1").get("/citas").get_data(as_text=True)
    assert "Control general" not in entrar(app, "paciente2").get("/citas").get_data(as_text=True)
    assert "Control general" not in entrar(app, "medico2").get("/citas").get_data(as_text=True)


def test_paciente_cancela_su_cita_pero_no_la_ajena(app, cita_de_paciente1):
    ajeno = entrar(app, "paciente2")
    assert ajeno.post(f"/citas/{cita_de_paciente1}/cancelar", data={"csrf_token": token(ajeno, "/registro")}).status_code == 404
    propio = entrar(app, "paciente1")
    propio.post(f"/citas/{cita_de_paciente1}/cancelar", data={"csrf_token": token(propio, "/registro")})
    with app.app_context():
        assert db.session.get(Cita, cita_de_paciente1).estado == "cancelada"


def test_crear_cita_valida_y_rechaza_fecha_pasada_o_medico_invalido(app):
    c = entrar(app, "paciente1")
    with app.app_context():
        medico = Usuario.query.filter_by(usuario="medico1").one().id
        otro_paciente = Usuario.query.filter_by(usuario="paciente2").one().id
    futura = (datetime.now() + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M")
    pasada = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M")
    base = {"motivo": "Dolor de cabeza", "csrf_token": token(c, "/citas/nueva")}
    assert c.post("/citas/nueva", data={**base, "medico_id": medico, "fecha_hora": futura}).status_code == 302
    assert c.post("/citas/nueva", data={**base, "medico_id": medico, "fecha_hora": pasada}).status_code == 200
    # medico_id que no es un médico (es otro paciente): la validación lo rechaza
    assert c.post("/citas/nueva", data={**base, "medico_id": otro_paciente, "fecha_hora": futura}).status_code == 200
    with app.app_context():
        assert Cita.query.count() == 1


def test_admin_gestiona_cuentas_y_no_se_desactiva_a_si_mismo(app):
    a = entrar(app, "admin")
    assert "paciente1" in a.get("/admin/usuarios").get_data(as_text=True)
    with app.app_context():
        pid = Usuario.query.filter_by(usuario="paciente1").one().id
        aid = Usuario.query.filter_by(usuario="admin").one().id
    t = token(a, "/registro")
    a.post(f"/admin/usuarios/{pid}/estado", data={"csrf_token": t})
    with app.app_context():
        assert db.session.get(Usuario, pid).activo is False
    assert a.post(f"/admin/usuarios/{aid}/estado", data={"csrf_token": t}).status_code == 404


def test_admin_crea_medico(app):
    a = entrar(app, "admin")
    r = a.post("/admin/medicos/nuevo", data={"usuario": "dr.nuevo", "nombre": "Dr Nuevo", "clave": "OtraClave-12345",
                                             "confirmar": "OtraClave-12345", "csrf_token": token(a, "/admin/medicos/nuevo")})
    assert r.status_code == 302
    with app.app_context():
        assert Usuario.query.filter_by(usuario="dr.nuevo").one().rol == "medico"
