# MediCitas

Aplicación web de gestión de citas médicas, construida como Proyecto Integrador
"Del diseño a la operación" (Aplicaciones Seguras, Maestría en Seguridad Informática, UTP).

> **Todos los datos son ficticios.** No ingrese información personal real.

## Qué hace
- Pacientes: se registran, solicitan, ven y cancelan **sus** citas.
- Médicos: ven las citas que se les asignan y agregan notas clínicas.
- Administrador: gestiona cuentas (crear médicos, activar/desactivar). **No** ve datos clínicos (mínimo privilegio).

## Ejecutar en local
```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1   |  Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
```
Defina las variables de entorno (nunca las escriba en archivos versionados):

| Variable | Obligatoria | Descripción |
|---|---|---|
| `SECRET_KEY` | Sí | Clave para firmar sesiones. Sin ella la app **no arranca**. |
| `ADMIN_PASSWORD`, `MEDICO_PASSWORD`, `PACIENTE_PASSWORD` | No | Si existen (≥12 caracteres) se crean cuentas demo. |
| `COOKIE_SECURE` | No | `1` por defecto. Use `0` solo en local sin HTTPS. |
| `DATABASE_URL` | No | Por defecto SQLite local. |
| `PORT` | No | Puerto en contenedor (default 8000). |

```bash
python -c "import secrets; print(secrets.token_hex(32))"   # genere SECRET_KEY
pytest --cov=app                                            # pruebas
```

## Documentación
`docs/01-modelo-de-amenazas.md` · `docs/02-analisis-de-vulnerabilidades.md` · `docs/03-controles.md` ·
`docs/04-sast.md` · `docs/06-nube.md` · `docs/07-incidente.md` · `docs/INFORME.md` · `USO_DE_IA.md`
