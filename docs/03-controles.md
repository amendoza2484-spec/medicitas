# Check 3 — Controles de seguridad implementados

Cada control enlaza de forma **permanente** (commit `c7a668511863f0169fe501b8a1ca18326f7b67cd`) a las líneas de código que lo implementan.

| Control | Amenazas que mitiga | Código |
|---|---|---|
| Contraseñas con Argon2id | T01, H10 | [app/seguridad.py:12-12](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/seguridad.py#L12) |
| Verificación sin revelar si el usuario existe | T10, H9 | [app/seguridad.py:20-27](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/seguridad.py#L20-L27) |
| Cookie de sesión HttpOnly, Secure y SameSite | T02, H6 | [app/config.py:12-15](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/config.py#L12-L15) |
| Sesión nueva al autenticar y expiración | T02 | [app/auth.py:28-30](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/auth.py#L28-L30) |
| Cierre de sesión real (POST + CSRF) | T02 | [app/auth.py:61-66](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/auth.py#L61-L66) |
| Control de acceso por rol en el servidor | T14 | [app/seguridad.py:34-49](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/seguridad.py#L34-L49) |
| Control de acceso por objeto (IDOR) | T06, T09, H1 | [app/citas.py:12-20](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/citas.py#L12-L20) |
| El rol lo fija el servidor (mass assignment) | T03, H3 | [app/auth.py:49-51](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/auth.py#L49-L51) |
| Validación de entradas (registro) | T04 | [app/forms.py:17-28](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/forms.py#L17-L28) |
| Validación de entradas (cita) | T04 | [app/forms.py:32-40](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/forms.py#L32-L40) |
| Consultas parametrizadas con ORM | T04, H4 | [app/auth.py:25-26](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/auth.py#L25-L26) |
| Protección CSRF global | T05, H5 | [app/extensions.py:8-8](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/extensions.py#L8) |
| Límite de intentos por IP y por cuenta | T01, T13, H2 | [app/auth.py:12-20](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/auth.py#L12-L20) |
| Errores genéricos sin detalles internos | T11 | [app/__init__.py:54-78](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/__init__.py#L54-L78) |
| Secretos solo en variables de entorno | T11 | [app/config.py:7-7](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/config.py#L7) |
| La app no arranca sin SECRET_KEY | T11 | [app/__init__.py:20-22](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/__init__.py#L20-L22) |
| Cabeceras de seguridad | T12, A02 | [app/seguridad.py:52-62](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/seguridad.py#L52-L62) |
| Registro seguro: se limpian saltos de línea | T07, T08 | [app/seguridad.py:29-31](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/seguridad.py#L29-L31) |
| Cuentas de demostración desde variables de entorno | T11 | [app/__init__.py:89-104](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/__init__.py#L89-L104) |
| Administrador sin acceso a datos clínicos | T14 | [app/admin.py:14-16](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/app/admin.py#L14-L16) |
| Contenedor sin root | T15 | [Dockerfile:7-7](https://github.com/amendoza2484-spec/medicitas/blob/c7a668511863f0169fe501b8a1ca18326f7b67cd/Dockerfile#L7) |

Pruebas automáticas que verifican estos controles: [tests/](https://github.com/amendoza2484-spec/medicitas/tree/c7a668511863f0169fe501b8a1ca18326f7b67cd/tests).
