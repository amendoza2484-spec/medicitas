# Genera docs/03-controles.md con enlaces PERMANENTES a las lineas de codigo.
# Uso (desde la raiz del repositorio, con todo ya confirmado y subido):
#   powershell -ExecutionPolicy Bypass -File tools/generar_controles.ps1
$ErrorActionPreference = "Stop"
$sha = (git rev-parse HEAD).Trim()
$remoto = (git remote get-url origin).Trim() -replace '\.git$', ''
$base = "$remoto/blob/$sha"

# control | archivo | texto que identifica la primera linea | cuantas lineas abarca | amenaza que mitiga
$controles = @(
 @("Contraseñas con Argon2id",                  "app/seguridad.py",  "_ph = PasswordHasher", 1, "T01, H10"),
 @("Verificación sin revelar si el usuario existe", "app/seguridad.py", "def verificar", 8, "T10, H9"),
 @("Cookie de sesión HttpOnly, Secure y SameSite", "app/config.py", "SESSION_COOKIE_HTTPONLY", 4, "T02, H6"),
 @("Sesión nueva al autenticar y expiración",   "app/auth.py",       "session.clear()  # nueva", 3, "T02"),
 @("Cierre de sesión real (POST + CSRF)",       "app/auth.py",       "def logout", 7, "T02"),
 @("Control de acceso por rol en el servidor",  "app/seguridad.py",  "def rol_requerido", 16, "T14"),
 @("Control de acceso por objeto (IDOR)",       "app/citas.py",      "def _cita_propia_o_404", 9, "T06, T09, H1"),
 @("El rol lo fija el servidor (mass assignment)", "app/auth.py",    "El rol lo fija el servidor", 3, "T03, H3"),
 @("Validación de entradas (registro)",         "app/forms.py",      "class RegistroForm", 12, "T04"),
 @("Validación de entradas (cita)",             "app/forms.py",      "class CitaForm", 9, "T04"),
 @("Consultas parametrizadas con ORM",          "app/auth.py",       "Consulta parametrizada", 2, "T04, H4"),
 @("Protección CSRF global",                    "app/extensions.py", "csrf = CSRFProtect", 1, "T05, H5"),
 @("Límite de intentos en el inicio de sesión", "app/auth.py",       "@limiter.limit(lambda: current_app.config[`"LIMITE_LOGIN`"]", 2, "T01, T13, H2"),
 @("Errores genéricos sin detalles internos",   "app/__init__.py",   "def pagina_error", 25, "T11"),
 @("Secretos solo en variables de entorno",     "app/config.py",     "SECRET_KEY = os.environ", 1, "T11"),
 @("La app no arranca sin SECRET_KEY",          "app/__init__.py",   "if not app.config.get(`"SECRET_KEY`")", 3, "T11"),
 @("Cabeceras de seguridad",                    "app/seguridad.py",  "def agregar_cabeceras", 11, "T12, A02"),
 @("Registro seguro: se limpian saltos de línea", "app/seguridad.py", "def limpiar", 3, "T07, T08"),
 @("Cuentas de demostración desde variables de entorno", "app/__init__.py", "def _sembrar_datos_demo", 16, "T11"),
 @("Administrador sin acceso a datos clínicos", "app/admin.py",      "def usuarios", 3, "T14"),
 @("Contenedor sin root",                       "Dockerfile",        "useradd --uid 10001", 1, "T15")
)

$salida = @("# Check 3 — Controles de seguridad implementados", "",
  "Cada control enlaza de forma **permanente** (commit ``$sha``) a las líneas de código que lo implementan.", "",
  "| Control | Amenazas que mitiga | Código |", "|---|---|---|")
foreach ($c in $controles) {
  $lineas = Get-Content -Encoding UTF8 $c[1]
  $inicio = 0
  for ($i = 0; $i -lt $lineas.Count; $i++) { if ($lineas[$i].Contains($c[2])) { $inicio = $i + 1; break } }
  if ($inicio -eq 0) { Write-Warning "No se encontro: $($c[0])"; continue }
  $fin = [Math]::Min($inicio + $c[3] - 1, $lineas.Count)
  $rango = if ($fin -gt $inicio) { "#L$inicio-L$fin" } else { "#L$inicio" }
  $salida += "| $($c[0]) | $($c[4]) | [$($c[1]):$inicio-$fin]($base/$($c[1])$rango) |"
}
$salida += ""
$salida += "Pruebas automáticas que verifican estos controles: [tests/]($remoto/tree/$sha/tests)."
$salida | Set-Content -Encoding UTF8 docs/03-controles.md
Write-Host "Generado docs/03-controles.md con el commit $sha"
