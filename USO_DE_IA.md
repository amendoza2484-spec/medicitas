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
> Revise y ajuste esta lista con lo que **usted** realmente corrija durante el proyecto.

- Las primeras pruebas fallaron: el auxiliar que extrae el token CSRF asumía un orden fijo de atributos HTML y las páginas con sesión iniciada no tenían formularios con token. Se corrigió la expresión regular y se obtiene el token desde `/registro`.
- Las pruebas contenían contraseñas literales que Gitleaks podía marcar como secreto; se reemplazaron por valores generados en tiempo de ejecución.
- El limitador de intentos usa memoria del proceso: se fijó **un solo worker** de gunicorn para que el conteo sea coherente.
- La IA asumió que yo mismo podría aprobar mis cambios; no es cierto en general. Se consultó al profesor, que autorizó el trabajo individual, y se documenta como excepción (PR + checks obligatorios, `production` con revisor propio, sin bypass).
- COMPLETAR: hallazgos de SonarQube Cloud que la IA no anticipó y cómo se corrigieron.
- COMPLETAR: cualquier otro ajuste hecho durante el despliegue en Render.
