import logging
import os

from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_login import current_user
from werkzeug.middleware.proxy_fix import ProxyFix

from .config import Config
from .extensions import csrf, db, limiter, login_manager
from .models import Usuario
from .seguridad import agregar_cabeceras, hashear, limpiar, log


def create_app(config=None):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    app = Flask(__name__)
    app.config.from_object(Config)
    if config:
        app.config.update(config)
    if not app.config.get("SECRET_KEY"):
        # Falla cerrado: sin clave secreta la aplicación no arranca
        raise RuntimeError("Falta la variable de entorno SECRET_KEY")

    # Detrás del proxy de Render: tomar la IP real del cliente (solo N proxies de confianza)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=app.config["PROXIES_CONFIABLES"], x_proto=1, x_host=1)

    db.init_app(app)
    csrf.init_app(app)
    limiter.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.session_protection = "strong"

    from .admin import bp as admin_bp
    from .auth import bp as auth_bp
    from .citas import bp as citas_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(citas_bp)
    app.register_blueprint(admin_bp)
    app.after_request(agregar_cabeceras)

    @app.get("/")
    def inicio():
        if current_user.is_authenticated:
            return redirect(url_for("citas.listar"))
        return redirect(url_for("auth.login"))

    @app.get("/health")
    @limiter.exempt
    def health():
        return jsonify(status="ok")

    def pagina_error(codigo, titulo, mensaje):
        return render_template("error.html", codigo=codigo, titulo=titulo, mensaje=mensaje), codigo

    @app.errorhandler(400)
    def e400(_):
        return pagina_error(400, "Solicitud inválida", "La solicitud no pudo procesarse. Vuelve a intentarlo.")

    @app.errorhandler(403)
    def e403(_):
        return pagina_error(403, "Acceso denegado", "No tienes permiso para esta acción.")

    @app.errorhandler(404)
    def e404(_):
        return pagina_error(404, "No encontrado", "El recurso no existe.")

    @app.errorhandler(405)
    def e405(_):
        return pagina_error(405, "Método no permitido", "Esa acción no está disponible.")

    @app.errorhandler(429)
    def e429(_):
        log.warning("limite_intentos ip=%s ruta=%s", limpiar(request.remote_addr), limpiar(request.path))
        return pagina_error(429, "Demasiados intentos", "Espera un minuto antes de volver a intentarlo.")

    @app.errorhandler(500)
    def e500(_):
        # El detalle va al log del servidor; al usuario solo un mensaje genérico
        return pagina_error(500, "Error interno", "Ocurrió un error. Inténtalo más tarde.")

    with app.app_context():
        db.create_all()
        _sembrar_datos_demo()
    return app


def _sembrar_datos_demo():
    """Crea cuentas FICTICIAS de demostración. Las claves vienen de variables de entorno
    (Render); si no están definidas no se crea nada."""
    cuentas = [
        ("admin", "Administrador MediCitas", "admin", "ADMIN_PASSWORD"),
        ("dra.perez", "Dra. Ana Pérez", "medico", "MEDICO_PASSWORD"),
        ("dr.gomez", "Dr. Luis Gómez", "medico", "MEDICO_PASSWORD"),
        ("paciente1", "Paciente Uno", "paciente", "PACIENTE_PASSWORD"),
        ("paciente2", "Paciente Dos", "paciente", "PACIENTE_PASSWORD"),
    ]
    for usuario, nombre, rol, variable in cuentas:
        clave = os.environ.get(variable, "")
        if len(clave) < 12 or Usuario.query.filter_by(usuario=usuario).first():
            continue
        db.session.add(Usuario(usuario=usuario, nombre=nombre, rol=rol, clave_hash=hashear(clave)))
    db.session.commit()
