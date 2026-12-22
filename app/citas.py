from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from .extensions import db
from .forms import AccionForm, CitaForm, NotaForm
from .models import Cita, Usuario
from .seguridad import limpiar, log, rol_requerido

bp = Blueprint("citas", __name__)


def _cita_propia_o_404(cita_id):
    """Control de acceso por OBJETO: solo el paciente o el médico de la cita pueden verla.
    Se responde 404 (no 403) para no revelar qué ids existen."""
    cita = db.session.get(Cita, cita_id)
    if cita is None or current_user.id not in (cita.paciente_id, cita.medico_id):
        if cita is not None:
            log.warning("acceso_objeto_denegado usuario=%r cita=%s", limpiar(current_user.usuario), cita_id)
        abort(404)
    return cita


@bp.get("/citas")
@rol_requerido("paciente", "medico")
def listar():
    columna = Cita.paciente_id if current_user.rol == "paciente" else Cita.medico_id
    citas = Cita.query.filter(columna == current_user.id).order_by(Cita.fecha_hora).all()
    return render_template("citas.html", citas=citas, accion=AccionForm())


@bp.route("/citas/nueva", methods=["GET", "POST"])
@rol_requerido("paciente")
def nueva():
    form = CitaForm()
    medicos = Usuario.query.filter_by(rol="medico", activo=True).order_by(Usuario.nombre).all()
    form.medico_id.choices = [(m.id, m.nombre) for m in medicos]
    if form.validate_on_submit():
        # medico_id ya se validó contra la lista de médicos activos (choices)
        db.session.add(Cita(paciente_id=current_user.id, medico_id=form.medico_id.data,
                            fecha_hora=form.fecha_hora.data, motivo=form.motivo.data.strip()))
        db.session.commit()
        log.info("cita_creada paciente=%r", limpiar(current_user.usuario))
        flash("Cita solicitada", "ok")
        return redirect(url_for("citas.listar"))
    return render_template("nueva_cita.html", form=form)


@bp.get("/citas/<int:cita_id>")
@login_required
def ver(cita_id):
    cita = _cita_propia_o_404(cita_id)
    return render_template("cita.html", cita=cita, form=NotaForm(), accion=AccionForm())


@bp.post("/citas/<int:cita_id>/nota")
@rol_requerido("medico")
def agregar_nota(cita_id):
    cita = _cita_propia_o_404(cita_id)
    if cita.medico_id != current_user.id:
        abort(404)
    form = NotaForm()
    if form.validate_on_submit():
        cita.nota = form.nota.data.strip()
        cita.estado = "atendida"
        db.session.commit()
        log.info("nota_registrada medico=%r cita=%s", limpiar(current_user.usuario), cita.id)
        flash("Nota guardada", "ok")
    else:
        flash("La nota debe tener entre 3 y 500 caracteres", "error")
    return redirect(url_for("citas.ver", cita_id=cita.id))


@bp.post("/citas/<int:cita_id>/cancelar")
@rol_requerido("paciente")
def cancelar(cita_id):
    cita = _cita_propia_o_404(cita_id)
    if cita.paciente_id != current_user.id or cita.estado != "programada":
        abort(404)
    if AccionForm().validate_on_submit():
        cita.estado = "cancelada"
        db.session.commit()
        flash("Cita cancelada", "ok")
    return redirect(url_for("citas.listar"))
