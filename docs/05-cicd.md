# Check 5 — Pipeline CI/CD seguro

Repositorio: https://github.com/amendoza2484-spec/medicitas

## Controles del pipeline (`.github/workflows/pipeline.yml`)
| Control | Cómo está implementado |
|---|---|
| SAST bloqueante | Job `sast`: pruebas con cobertura + SonarQube Cloud con `-Dsonar.qualitygate.wait=true` |
| Secretos | Job `secretos`: Gitleaks; los tests no contienen secretos literales (se generan en ejecución) |
| Dependencias | Job `dependencias`: `pip-audit`; instalación con `--require-hashes --only-binary=:all:`; Dependabot semanal (pip, github-actions, docker) |
| Imagen | Job `imagen`: contenedor sin root (uid 10001), escaneo Trivy 0.57.1 fijado por versión; la imagen escaneada es la que se publica |
| Publicación | Job `publicar`: solo en `main`, entorno `production` con aprobación, push a GHCR etiquetado por SHA, SBOM (SPDX) y Deploy Hook de Render con la imagen exacta |
| Acciones fijadas por SHA | Todas las acciones de terceros usan el SHA completo del commit, no una etiqueta móvil |
| Monitoreo | `monitoreo.yml` cada 6 h: disponibilidad, cabeceras y reescaneo de la imagen en producción |

## Protección de la rama `main` (ruleset `proteger-main`, activo, sin lista de bypass)
- Pull request obligatorio, bloqueo de borrado y de *force push*.
- Checks obligatorios: `sast`, `secretos`, `dependencias`, `imagen` (captura `evidencias/01-ruleset-proteger-main.png`).
- `CODEOWNERS`: `/.github/` y `/Dockerfile` pertenecen al responsable del repositorio.

## Entorno `production`
- Revisor requerido, solo desde la rama `main`, sin bypass de administradores (captura `evidencias/02-entorno-production.png`).
- El Deploy Hook de Render vive como **secreto del entorno** `RENDER_DEPLOY_HOOK`, no del repositorio.

## Excepción autorizada: trabajo individual
El proyecto lo realiza **una sola persona**, con autorización del profesor (captura `evidencias/16-confirmacion-profesor.png`). Como el autor no puede aprobar su propio pull request, el ruleset exige pull request y checks verdes con **0 aprobaciones**, y el revisor del entorno `production` es el mismo autor con "Prevent self-review" desactivado. Se mantienen los demás controles; **no hay bypass**. En un equipo se exigiría la aprobación de otro integrante y la revisión de `CODEOWNERS`.

## Evidencia
| Qué | Enlace |
|---|---|
| Pull request fusionado con checks obligatorios | https://github.com/amendoza2484-spec/medicitas/pull/6 (`evidencias/03-pr6-checks-requeridos.png`) |
| Segundo pull request (límite por cuenta) | https://github.com/amendoza2484-spec/medicitas/pull/7 |
| Ejecución en verde sobre `main` con `publicar` aprobado | https://github.com/amendoza2484-spec/medicitas/actions/runs/51225321511 y https://github.com/amendoza2484-spec/medicitas/actions/runs/51232833086 |
| Espera de aprobación en `production` | `evidencias/04-run-publicar-espera-aprobacion.png` |
| Despliegue terminado | `evidencias/05-run-publicar-verde.png` |
| Paquete en GHCR | https://github.com/users/amendoza2484-spec/packages/container/package/medicitas (`evidencias/17-ghcr-paquete.png`) |
| Dependabot: 5 PR abiertos | https://github.com/amendoza2484-spec/medicitas/pulls — son saltos de versión mayor (`checkout` 4→7, `gitleaks-action` 2→3…); **no se fusionan a ciegas**: primero se prueban en una rama porque podrían romper el pipeline |
