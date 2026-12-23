"""Genera docs/03-controles.md con enlaces PERMANENTES (por commit) a las lineas de codigo.

Uso (desde la raiz del repositorio, con todo ya confirmado y subido):
    $sha = (git rev-parse HEAD).Trim()
    $remoto = ((git remote get-url origin).Trim()) -replace '\.git$', ''
    docker run --rm -v "${PWD}:/w" -w /w python:3.12-slim python tools/generar_controles.py $sha $remoto
"""
import sys
from pathlib import Path

sha, remoto = sys.argv[1], sys.argv[2].rstrip("/")
base = f"{remoto}/blob/{sha}"

# control, archivo, texto que identifica la primera linea, cuantas lineas abarca, amenaza que mitiga
CONTROLES = [
    ('Contraseñas con Argon2id', 'app/seguridad.py', '_ph = PasswordHasher', 1, 'T01, H10'),
    ('Verificación sin revelar si el usuario existe', 'app/seguridad.py', 'def verificar', 8, 'T10, H9'),
    ('Cookie de sesión HttpOnly, Secure y SameSite', 'app/config.py', 'SESSION_COOKIE_HTTPONLY', 4, 'T02, H6'),
    ('Sesión nueva al autenticar y expiración', 'app/auth.py', 'session.clear()  # nueva', 3, 'T02'),
    ('Cierre de sesión real (POST + CSRF)', 'app/auth.py', 'def logout', 7, 'T02'),
    ('Control de acceso por rol en el servidor', 'app/seguridad.py', 'def rol_requerido', 16, 'T14'),
    ('Control de acceso por objeto (IDOR)', 'app/citas.py', 'def _cita_propia_o_404', 9, 'T06, T09, H1'),
    ('El rol lo fija el servidor (mass assignment)', 'app/auth.py', 'El rol lo fija el servidor', 3, 'T03, H3'),
    ('Validación de entradas (registro)', 'app/forms.py', 'class RegistroForm', 12, 'T04'),
    ('Validación de entradas (cita)', 'app/forms.py', 'class CitaForm', 9, 'T04'),
    ('Consultas parametrizadas con ORM', 'app/auth.py', 'Consulta parametrizada', 2, 'T04, H4'),
    ('Protección CSRF global', 'app/extensions.py', 'csrf = CSRFProtect', 1, 'T05, H5'),
    ('Límite de intentos por IP y por cuenta', 'app/auth.py', 'def _clave_por_cuenta', 9, 'T01, T13, H2'),
    ('Errores genéricos sin detalles internos', 'app/__init__.py', 'def pagina_error', 25, 'T11'),
    ('Secretos solo en variables de entorno', 'app/config.py', 'SECRET_KEY = os.environ', 1, 'T11'),
    ('La app no arranca sin SECRET_KEY', 'app/__init__.py', 'if not app.config.get("SECRET_KEY")', 3, 'T11'),
    ('Cabeceras de seguridad', 'app/seguridad.py', 'def agregar_cabeceras', 11, 'T12, A02'),
    ('Registro seguro: se limpian saltos de línea', 'app/seguridad.py', 'def limpiar', 3, 'T07, T08'),
    ('Cuentas de demostración desde variables de entorno', 'app/__init__.py', 'def _sembrar_datos_demo', 16, 'T11'),
    ('Administrador sin acceso a datos clínicos', 'app/admin.py', 'def usuarios', 3, 'T14'),
    ('Contenedor sin root', 'Dockerfile', 'useradd --uid 10001', 1, 'T15'),
]

salida = [
    "# Check 3 \u2014 Controles de seguridad implementados",
    "",
    f"Cada control enlaza de forma **permanente** (commit `{sha}`) a las l\u00edneas de c\u00f3digo que lo implementan.",
    "",
    "| Control | Amenazas que mitiga | C\u00f3digo |",
    "|---|---|---|",
]
faltan = []
for nombre, archivo, patron, cuantas, amenaza in CONTROLES:
    lineas = Path(archivo).read_text(encoding="utf-8").splitlines()
    inicio = next((i + 1 for i, linea in enumerate(lineas) if patron in linea), 0)
    if not inicio:
        faltan.append(nombre)
        continue
    fin = min(inicio + cuantas - 1, len(lineas))
    rango = f"#L{inicio}-L{fin}" if fin > inicio else f"#L{inicio}"
    salida.append(f"| {nombre} | {amenaza} | [{archivo}:{inicio}-{fin}]({base}/{archivo}{rango}) |")
salida += ["", f"Pruebas autom\u00e1ticas que verifican estos controles: [tests/]({remoto}/tree/{sha}/tests)."]
Path("docs/03-controles.md").write_text("\n".join(salida) + "\n", encoding="utf-8")
print(f"Generado docs/03-controles.md con el commit {sha}: {len(CONTROLES) - len(faltan)} controles")
for f in faltan:
    print("AVISO: no se encontro", f)
