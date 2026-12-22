import logging
from functools import wraps

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from flask import abort
from flask_login import current_user

from .extensions import login_manager

log = logging.getLogger("seguridad")
_ph = PasswordHasher()  # Argon2id con parámetros por defecto recomendados
_HASH_FALSO = _ph.hash("clave-que-nadie-usa-0123456789")


def hashear(clave):
    return _ph.hash(clave)


def verificar(clave_hash, clave):
    """Verifica la clave. Si el usuario no existe se compara contra un hash falso
    para que la respuesta tarde lo mismo (evita enumerar usuarios por tiempo)."""
    try:
        return _ph.verify(clave_hash or _HASH_FALSO, clave) and clave_hash is not None
    except (VerificationError, InvalidHashError):
        return False


def limpiar(valor, largo=64):
    """Quita saltos de línea (log injection) y limita el tamaño antes de registrar."""
    return str(valor).replace("\r", "").replace("\n", "")[:largo]


def rol_requerido(*roles):
    """Control de acceso en el servidor: la ruta solo la usan los roles indicados."""

    def decorador(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if not current_user.is_authenticated:
                return login_manager.unauthorized()
            if current_user.rol not in roles:
                log.warning("acceso_denegado usuario=%r rol=%s", limpiar(current_user.usuario), current_user.rol)
                abort(403)
            return vista(*args, **kwargs)

        return envoltura

    return decorador


def agregar_cabeceras(resp):
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
    )
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    resp.headers["Cache-Control"] = "no-store"
    return resp
