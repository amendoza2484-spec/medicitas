# Check 6 — Despliegue seguro en la nube (Render)

**URL pública:** https://medicitas-i3v4.onrender.com (solo HTTPS).
**Ejecución del pipeline que despliega (con aprobación del entorno `production`):** https://github.com/amendoza2484-spec/medicitas/actions/runs/51232833086
**Paquete de la imagen (GHCR, público):** https://github.com/users/amendoza2484-spec/packages/container/package/medicitas

## 1. Configuración segura
- **Solo HTTPS:** Render termina TLS; la aplicación envía HSTS y la cookie de sesión es `Secure`.
- **Debug apagado:** la aplicación no usa el modo debug; se sirve con `gunicorn`.
- **Secretos como variables de entorno de Render:** `SECRET_KEY`, `ADMIN_PASSWORD`, `MEDICO_PASSWORD`, `PACIENTE_PASSWORD` (cuentas ficticias de demostración). Nada de eso está en el repositorio.
- **Despliegue de la imagen exacta aprobada:** el job `publicar` empuja la imagen etiquetada con el SHA del commit y llama al Deploy Hook con esa imagen, solo después de la aprobación del entorno `production`.
- **Health check:** *Health Check Path* = `/health`.
- **Contenedor sin root** (uid 10001) y base de datos efímera en `/tmp` con datos ficticios.

## Evidencia del despliegue
- Render muestra el despliegue con *Trigger: Deploy Hook* y el SHA del commit aprobado (`e896392…`), estado **Live** (captura `evidencias/09-render-live-deploy-hook.png`).
- Pantalla de inicio de sesión servida por HTTPS (captura `evidencias/10-url-publica-login.png`).
- El servicio de Render tiene el auto-despliegue desactivado: solo el pipeline puede desplegar.
- Primer despliegue manual: imagen `9b151fb…`; despliegues siguientes: solo por Deploy Hook desde `publicar`.

## 2. Matriz de responsabilidad compartida
| Capa | Quién la asegura | Detalle |
|---|---|---|
| Instalaciones físicas y hardware | **Render** (y su proveedor de nube) | Centros de datos, energía, red física |
| Virtualización y sistema operativo del host | **Render** | Parches del host y aislamiento entre clientes |
| Red perimetral y TLS | **Render** | Proxy, terminación TLS, certificados y su renovación |
| Disponibilidad de la plataforma | **Render** | Orquestación y reinicios (el plan gratuito duerme tras 15 min sin tráfico) |
| Sistema operativo de la **imagen** | **Equipo** | `apt-get upgrade` en el Dockerfile y escaneo con Trivy |
| Contenedor y usuario sin privilegios | **Equipo** | `USER 10001`, imagen mínima `python:3.12-slim` |
| Código de la aplicación | **Equipo** | SAST, pruebas, revisión, controles de acceso |
| Dependencias | **Equipo** | pip-audit, Dependabot, SBOM |
| Datos | **Equipo** | Solo datos ficticios; sin datos personales reales |
| Identidades y acceso a Render, GitHub y SonarQube | **Equipo** | Cuentas propias, tokens de mínimo privilegio, revocación al terminar |
| Secretos | **Equipo** | Variables de entorno en Render y secretos en GitHub; rotación si se filtran |
| Configuración de la aplicación (cabeceras, cookies, CSRF) | **Equipo** | Código y monitoreo de cabeceras |
| Monitoreo y respuesta a incidentes | **Equipo** | Logs, `monitoreo.yml`, alertas por correo |

**Idea clave:** Render protege la infraestructura *sobre la que* corre la aplicación; la seguridad *de* la aplicación, de sus datos y de quién entra es del equipo.

## 3. Observación operativa (red en Render)
Detrás de Render, la aplicación ve como IP del cliente direcciones **privadas del proxy interno** (`10.x.x.x`, tres distintas durante la prueba), no la IP pública del cliente. Por eso el límite de intentos solo por IP no frenó la simulación de fuerza bruta y se añadió un límite **por cuenta** (ver `07-incidente.md`). Pendiente: identificar de forma fiable la cabecera con la IP real del cliente en Render antes de confiar en ella.
