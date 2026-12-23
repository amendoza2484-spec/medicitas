from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from .extensions import db, limiter
from .forms import AccionForm, LoginForm, RegistroForm
from .models import Usuario
from .seguridad import hashear, limpiar, log, verificar

bp = Blueprint("auth", __name__)


def _clave_por_cuenta():
    """Limita por cuenta objetivo: sigue funcionando aunque el ataque rote de IP o el proxy oculte la IP real."""
    return "cuenta:" + (request.form.get("usuario") or "").strip().lower()[:64]


@bp.route("/login", methods=["GET", "POST"])
@limiter.limit(lambda: current_app.config["LIMITE_LOGIN"], methods=["POST"])
@limiter.limit(lambda: current_app.config["LIMITE_LOGIN"], methods=["POST"], key_func=_clave_por_cuenta, scope="login-cuenta")
def login():
    if current_user.is_authenticated:
        return redirect(url_for("citas.listar"))
    form = LoginForm()
    if form.validate_on_submit():
        # Consulta parametrizada por el ORM (sin SQL armado con texto)
        usuario = Usuario.query.filter_by(usuario=form.usuario.data.strip().lower()).first()
        if verificar(usuario.clave_hash if usuario else None, form.clave.data) and usuario.activo:
            session.clear()  # nueva sesión al autenticar (evita fijación de sesión)
            login_user(usuario)
            session.permanent = True
            log.info("login_exitoso usuario=%r rol=%s", limpiar(usuario.usuario), usuario.rol)
            return redirect(url_for("citas.listar"))
        # La clave NUNCA se registra; el mensaje es el mismo exista o no el usuario
        log.warning("login_fallido usuario=%r ip=%s", limpiar(form.usuario.data), limpiar(request.remote_addr))
        flash("Credenciales inválidas", "error")
        return render_template("login.html", form=form), 401
    return render_template("login.html", form=form)


@bp.route("/registro", methods=["GET", "POST"])
@limiter.limit(lambda: current_app.config["LIMITE_REGISTRO"], methods=["POST"])
def registro():
    form = RegistroForm()
    if form.validate_on_submit():
        nombre_usuario = form.usuario.data.strip().lower()
        if Usuario.query.filter_by(usuario=nombre_usuario).first():
            flash("Ese usuario no está disponible", "error")
            return render_template("registro.html", form=form), 409
        # El rol lo fija el servidor: nunca se lee del formulario (evita escalada de privilegios)
        db.session.add(Usuario(usuario=nombre_usuario, nombre=form.nombre.data.strip(),
                               rol="paciente", clave_hash=hashear(form.clave.data)))
        db.session.commit()
        log.info("registro_paciente usuario=%r", limpiar(nombre_usuario))
        flash("Cuenta creada. Ya puedes iniciar sesión.", "ok")
        return redirect(url_for("auth.login"))
    return render_template("registro.html", form=form)


@bp.post("/logout")
@login_required
def logout():
    if AccionForm().validate_on_submit():
        log.info("logout usuario=%r", limpiar(current_user.usuario))
        logout_user()
        session.clear()
    return redirect(url_for("auth.login"))
