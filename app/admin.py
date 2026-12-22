from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user

from .extensions import db
from .forms import AccionForm, NuevoMedicoForm
from .models import Usuario
from .seguridad import hashear, limpiar, log, rol_requerido

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/usuarios")
@rol_requerido("admin")
def usuarios():
    # El administrador gestiona cuentas, pero NO ve datos clínicos (mínimo privilegio)
    return render_template("admin_usuarios.html", usuarios=Usuario.query.order_by(Usuario.id).all(), accion=AccionForm())


@bp.route("/medicos/nuevo", methods=["GET", "POST"])
@rol_requerido("admin")
def nuevo_medico():
    form = NuevoMedicoForm()
    if form.validate_on_submit():
        nombre_usuario = form.usuario.data.strip().lower()
        if Usuario.query.filter_by(usuario=nombre_usuario).first():
            flash("Ese usuario no está disponible", "error")
            return render_template("registro.html", form=form, titulo="Nuevo médico"), 409
        db.session.add(Usuario(usuario=nombre_usuario, nombre=form.nombre.data.strip(),
                               rol="medico", clave_hash=hashear(form.clave.data)))
        db.session.commit()
        log.info("medico_creado por=%r usuario=%r", limpiar(current_user.usuario), limpiar(nombre_usuario))
        return redirect(url_for("admin.usuarios"))
    return render_template("registro.html", form=form, titulo="Nuevo médico")


@bp.post("/usuarios/<int:usuario_id>/estado")
@rol_requerido("admin")
def cambiar_estado(usuario_id):
    objetivo = db.session.get(Usuario, usuario_id)
    if objetivo is None or objetivo.id == current_user.id:
        abort(404)
    if AccionForm().validate_on_submit():
        objetivo.activo = not objetivo.activo
        db.session.commit()
        log.warning("estado_cuenta_cambiado por=%r usuario=%r activo=%s", limpiar(current_user.usuario),
                    limpiar(objetivo.usuario), objetivo.activo)
    return redirect(url_for("admin.usuarios"))
