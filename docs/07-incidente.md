# Check 7 — Monitoreo y respuesta a incidentes

## 1. Monitoreo implementado
- `GET /health` → `{"status":"ok"}`; *Health Check Path* configurado en Render.
- Cabeceras de seguridad en todas las respuestas (CSP, `X-Content-Type-Options`, `X-Frame-Options`, HSTS, `Referrer-Policy`).
- Registro de eventos de seguridad **sin datos sensibles**: `login_exitoso`, `login_fallido`, `limite_intentos`, `acceso_denegado`, `acceso_objeto_denegado`, `nota_registrada`, `estado_cuenta_cambiado`.
- Workflow `monitoreo.yml` (cada 6 horas y a demanda): jobs `disponibilidad`, `cabeceras` y `reescaneo` (Trivy sobre la imagen `:produccion`).
- Alertas por correo de GitHub para workflows fallidos.
- Ejecución en verde: `REEMPLAZAR_URL_RUN_MONITOREO`

## 2. Informe del incidente simulado: fuerza bruta contra `/login`
> COMPLETAR con los datos reales de la simulación (hora, intentos, códigos obtenidos, líneas del log).

| Dato | Valor |
|---|---|
| Fecha y hora (UTC-5) | COMPLETAR |
| Origen | Equipo, contra su propia aplicación (`tools/simular_fuerza_bruta.py`) |
| Usuario objetivo | `paciente1` (cuenta ficticia) |
| Intentos realizados | COMPLETAR |

### Línea de tiempo
| Hora | Evento |
|---|---|
| COMPLETAR | Inicio de la simulación |
| COMPLETAR | Intentos 1 a 5: respuesta 401 y registro `login_fallido` |
| COMPLETAR | Intento 6 en adelante: respuesta 429 y registro `limite_intentos` |
| COMPLETAR | Revisión de logs en Render y confirmación de que la clave no aparece |

### Cómo se detectó
Los eventos `login_fallido` y `limite_intentos` quedaron en los logs de Render (captura en `evidencias/`).

### Cómo se contuvo
El límite de 5 intentos por minuto devolvió `429` a partir del sexto intento; ningún intento tuvo éxito.

### Evidencia en los logs
(captura de Render Logs en `evidencias/`; la contraseña no aparece)

### Qué se mejoraría
- Límite también **por cuenta**, no solo por IP, y bloqueo temporal tras varios intentos.
- Alerta automática (correo o Teams) cuando aparezca `limite_intentos`, en lugar de revisar logs a mano.
- Almacenamiento compartido (por ejemplo Redis) para el límite si se usan varios procesos.
- Logs centralizados con retención.
