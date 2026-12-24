# Check 7 — Monitoreo y respuesta a incidentes

## 1. Monitoreo implementado
- `GET /health` → `{"status":"ok"}`; *Health Check Path* configurado en Render (peticiones cada ~5 s visibles en los logs).
- Cabeceras de seguridad en todas las respuestas (CSP, `X-Content-Type-Options`, `X-Frame-Options`, HSTS, `Referrer-Policy`, `Permissions-Policy`).
- Registro de eventos de seguridad **sin datos sensibles**: `login_exitoso`, `login_fallido`, `limite_intentos`, `acceso_denegado`, `acceso_objeto_denegado`, `nota_registrada`, `estado_cuenta_cambiado`. Nunca se registra la contraseña y se eliminan saltos de línea (log injection).
- Workflow `monitoreo.yml` (cada 6 horas y a demanda): jobs `disponibilidad`, `cabeceras` y `reescaneo` (Trivy sobre la imagen `:produccion`).
- Alertas por correo de GitHub Actions para workflows fallidos.
- **Ejecución en verde:** https://github.com/amendoza2484-spec/medicitas/actions/runs/51228756871 (captura `evidencias/11-monitoreo-verde.png`).

## 2. Informe del incidente simulado: fuerza bruta contra `/login`

| Dato | Valor |
|---|---|
| Fecha | 22 de diciembre de 2026 (hora local UTC-5; los logs de Render están en UTC: +5 h) |
| Origen | Equipo, contra su propia aplicación (`tools/simular_fuerza_bruta.py`) |
| Objetivo | `https://medicitas-i3v4.onrender.com/login`, usuario ficticio `paciente1` |
| Método | 12 intentos seguidos por ejecución con contraseñas inventadas que no existen |
| Alcance | Solo el sistema del proyecto; sin datos reales |

### Línea de tiempo (hora local)
| Hora | Evento |
|---|---|
| 9:35 p. m. | Primera simulación: 12 respuestas **HTTP 400**. El script no enviaba `Referer` y la protección CSRF de Flask-WTF (HTTPS) rechazó las peticiones antes de comprobar contraseñas. Se corrigió el script. |
| 9:46 p. m. | Segunda y tercera ejecución (24 intentos): **todos HTTP 401, ningún 429**. El límite de intentos **no actuó** (captura `evidencias/12-fuerza-bruta-antes.png`). En los logs hay 24 `login_fallido` sin `ip=` y ningún `limite_intentos` (`evidencias/14-logs-antes.png`). |
| 9:46–10:00 p. m. | Análisis: reproducido en local con `gunicorn` el límite sí funciona; en Render la IP que ve la app es la de un proxy interno privado. Corrección: límite también **por cuenta** (PR #7), prueba automática que falla sin la corrección y pasa con ella (29 pruebas, 97 % de cobertura). |
| 9:59 p. m. | Pull request #7 fusionado, despliegue aprobado en `production` (run `51232833086`), Render **Live** con el commit `e896392`. |
| 10:07:44 p. m. | Nueva simulación: intentos 1–5 **HTTP 401**; intentos 6–12 **HTTP 429** (`evidencias/13-fuerza-bruta-despues.png`). |
| 10:07:59–10:08:06 p. m. | Render registra 5 `login_fallido` con `usuario='paciente1'` e `ip=` privadas (`10.25.77.91`, `10.25.145.133`, `10.24.197.78`). |
| 10:08:06 p. m. | Render registra `limite_intentos` y el mensaje `ratelimit 5 per 1 minute (cuenta:paciente1) exceeded at endpoint: auth.login:login-cuenta` (`evidencias/15-logs-despues.png`). |
| 10:08:30 p. m. | Otra ejecución dentro del mismo minuto: 12 respuestas **429** (el bloqueo sigue vigente). |

### Cómo se detectó
- Por la propia simulación (salida de la herramienta) y por el análisis de los logs: la ausencia de `limite_intentos` junto a decenas de `login_fallido` seguidos contra la misma cuenta es la señal que debería alertar a un operador.
- Después de la corrección, los eventos `login_fallido` y `limite_intentos` quedan registrados con la hora, el usuario objetivo y la IP vista por la aplicación.

### Causa raíz
- Render reparte el tráfico entre varios proxies internos y la aplicación recibe como `remote_addr` una dirección privada que **cambia entre peticiones** (tres distintas en la prueba). Con 12 intentos repartidos entre tres "clientes", ninguno superó el límite de 5 por minuto.
- El diseño original asumía que la IP identificaba al atacante. Detrás de un proxy no es una suposición segura, y un atacante real también puede rotar de IP.

### Cómo se contuvo
- Límite de **5 intentos por minuto por cuenta objetivo**, independiente de la IP (`app/auth.py`, función `_clave_por_cuenta`), además del límite por IP. A partir del sexto intento la respuesta es `429` y ningún intento tuvo éxito.
- Contrapartida aceptada: un atacante podría bloquear una cuenta ajena durante un minuto. Es un riesgo menor que permitir adivinar contraseñas.

### Evidencia en los logs
Capturas en `docs/evidencias/` (`14-logs-antes.png` y `15-logs-despues.png`). La contraseña no aparece en ninguna línea. Las direcciones `10.x.x.x` son privadas de Render, no del equipo.

### Verificación
- Prueba automática `test_limite_por_cuenta_aunque_cambie_la_ip` (7 IPs distintas contra la misma cuenta → 429 desde el sexto intento). Se comprobó que **falla sin la corrección**.
- Simulación en producción posterior al despliegue (tabla anterior).

### Qué se mejoraría
- Identificar de forma fiable la **IP real del cliente** en Render (cabecera del proxy confiable) y registrarla.
- Bloqueo temporal progresivo por cuenta y notificación al usuario legítimo.
- **Alerta automática** (correo o Teams) cuando aparezca `limite_intentos`, en lugar de revisar logs a mano.
- Almacenamiento compartido (Redis) para los límites si se usan varios procesos o réplicas.
- Logs centralizados con retención y alertas por patrones.
- MFA para médicos y administradores.

## 3. Hallazgo adicional de operación
Durante el arranque del contenedor apareció `Control server error: [Errno 13] Permission denied: '/home/app'`: gunicorn 27 intentaba crear su socket de control en el directorio personal del usuario no-root, que no existe a propósito. No afectó al servicio (`/health` 200). Se corrigió con `--no-control-socket` en el `Dockerfile` (captura del error original: `evidencias/18-gunicorn-error-permisos.png`).
