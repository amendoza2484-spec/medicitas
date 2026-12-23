# Uso de IA en este proyecto

**Autor:** Augusto Mendoza (proyecto individual, autorizado por el profesor).
**Herramienta:** Claude (Anthropic), en conversación de chat/agente de código.

## Para qué tareas se usó
- Esqueleto de la aplicación Flask, formularios, plantillas y pruebas automatizadas.
- Borradores del pipeline de GitHub Actions y de los documentos `docs/`.
- Revisión de la lista OWASP Top 10:2025 y cálculo de vectores CVSS.

## Reglas que se respetaron
- No se compartieron secretos, tokens, `.env` ni datos personales en el chat.
- Dependencias verificadas en PyPI y con `pip-audit` (sin vulnerabilidades conocidas).
- Ningún control se deshabilitó para "pasar" (sin `continue-on-error`, sin `--exit-code 0`, sin bypass en el ruleset).
- Todo el código fue leído y probado por el autor, que puede explicar cada línea.

## Prompts representativos
1. "Construye una app web MediCitas en Flask con login, roles paciente/médico/administrador, control de acceso por rol y por objeto, Argon2id, CSRF y límite de intentos."
2. "Adapta el pipeline del laboratorio de CI/CD seguro a este proyecto: Sonar con Quality Gate bloqueante, Gitleaks, pip-audit, Trivy, publicación en GHCR con aprobación y despliegue en Render."
3. "Genera el modelo de amenazas STRIDE (≥12 amenazas) y el análisis OWASP con vectores CVSS para esta app."

## Qué hubo que corregir de lo que propuso la IA
- **Pruebas frágiles:** el auxiliar que extrae el token CSRF asumía un orden fijo de atributos HTML y las páginas con sesión iniciada no tenían formularios con token. Se corrigió la expresión regular y se obtiene el token desde `/registro`.
- **Falsos positivos de Gitleaks:** las pruebas contenían contraseñas literales; se reemplazaron por valores generados en tiempo de ejecución.
- **Límite de intentos que no funcionaba en producción:** la IA propuso limitar solo por IP y las pruebas locales pasaban, pero detrás de Render la aplicación ve varias IP internas rotativas y la fuerza bruta no se frenó (24 intentos sin 429). Se detectó con la simulación del Check 7, se añadió un límite por cuenta y una prueba que falla sin la corrección.
- **Script de simulación incorrecto:** la primera versión no enviaba la cabecera `Referer` y la protección CSRF sobre HTTPS la rechazó (HTTP 400). Se corrigió.
- **Instalación de dependencias insegura:** el pipeline y el `Dockerfile` instalaban con `pip install` sin hashes ni `--only-binary`; SonarQube lo marcó (6 incidencias) y se corrigió con archivos de requisitos con hashes (PR #6).
- **Un solo worker de gunicorn:** los límites en memoria solo son coherentes con un proceso; se fijó `--workers 1`.
- **Error de permisos de gunicorn** al arrancar como usuario sin privilegios (socket de control en un directorio inexistente); se añadió `--no-control-socket`.
- **Suposición sobre aprobaciones:** la IA dio a entender que el autor podría aprobar sus cambios. No es así por defecto: se consultó al profesor, que autorizó el trabajo individual, y se documenta como excepción en `docs/05-cicd.md`.
- **Actualizaciones de Dependabot:** son saltos de versión mayor; no se fusionan a ciegas porque podrían romper el pipeline.
