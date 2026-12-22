# Check 2 — Análisis de vulnerabilidades (OWASP Top 10, CWE y CVSS)

Referencia: [OWASP Top 10:2025](https://owasp.org/Top10/2025/). Las puntuaciones CVSS v3.1 corresponden a la vulnerabilidad **si el control no existiera**; la última columna indica el control aplicado y el riesgo residual.

## 1. Revisión contra las 10 categorías de OWASP Top 10:2025
| Categoría | ¿Aplica? | Cómo se podría explotar en MediCitas | Control |
|---|---|---|---|
| A01 Broken Access Control | Sí | Cambiar el `id` en `/citas/<id>` (IDOR) o abrir `/admin/usuarios` siendo paciente | Roles en servidor + control por objeto con 404 |
| A02 Security Misconfiguration | Sí | `debug` activo, cabeceras ausentes, cookie sin `Secure` | Cabeceras de seguridad, cookie endurecida, `SECRET_KEY` obligatoria, monitoreo de cabeceras |
| A03 Software Supply Chain Failures | Sí | Paquete vulnerable o inventado (*slopsquatting*), acción de CI comprometida, imagen con CVE | `pip-audit`, Dependabot, Trivy, acciones fijadas por SHA, SBOM |
| A04 Cryptographic Failures | Sí | Contraseñas con hash débil o en texto plano; tráfico sin TLS | Argon2id; solo HTTPS (HSTS y cookie Secure) |
| A05 Injection | Sí | SQL armado con texto; XSS por salida sin escapar | ORM parametrizado; autoescape y CSP |
| A06 Insecure Design | Sí | Registro que acepta el rol desde el cliente; administrador con acceso a datos clínicos | Rol fijado por el servidor; mínimo privilegio del administrador; modelo STRIDE previo |
| A07 Authentication Failures | Sí | Fuerza bruta, claves débiles, sesiones sin expirar | Límite de intentos, clave de 12+ caracteres, sesión de 30 min, regeneración al autenticar |
| A08 Software or Data Integrity Failures | Sí | Desplegar una imagen distinta a la aprobada | La imagen se construye una vez, se escanea y se despliega por su SHA tras aprobación |
| A09 Security Logging and Alerting Failures | Sí | Ataque sin dejar rastro, o logs con claves | Eventos de seguridad sin datos sensibles; monitoreo con alerta por correo |
| A10 Mishandling of Exceptional Conditions | Sí | Errores que revelan trazas o dejan la app en estado inseguro | Manejadores de error genéricos; la app falla cerrada sin `SECRET_KEY` |

## 2. Hallazgos concretos (10)
| # | Hallazgo | CWE | Vector CVSS v3.1 | Puntaje | Severidad | Control aplicado / riesgo residual |
|---|---|---|---|---|---|---|
| H1 | IDOR: leer citas/notas de otro usuario cambiando el id | CWE-639 | `AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N` | 6.5 | Media | Control por objeto con 404; probado. Residual bajo |
| H2 | Fuerza bruta en `/login` | CWE-307 | `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N` | 7.4 | Alta | 5 intentos/min por IP; registro y alerta. Residual: límite por IP (no por cuenta) |
| H3 | Escalada de privilegios por *mass assignment* en el registro | CWE-915 | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:N` | 9.1 | Crítica | Rol fijado en el servidor; probado. Residual bajo |
| H4 | Inyección SQL | CWE-89 | `AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H` | 9.8 | Crítica | ORM parametrizado + validación; SAST. Residual bajo |
| H5 | CSRF en acciones de estado | CWE-352 | `AV:N/AC:L/PR:N/UI:R/S:U/C:N/I:H/A:N` | 6.5 | Media | Token CSRF + SameSite=Lax. Residual bajo |
| H6 | Cookie de sesión sin banderas / sesión sin expirar | CWE-614, CWE-1004 | `AV:N/AC:H/PR:N/UI:R/S:U/C:H/I:H/A:N` | 6.8 | Media | HttpOnly, Secure, SameSite, 30 min. Residual bajo |
| H7 | Componentes con vulnerabilidades o paquetes inventados | CWE-1395 | `AV:N/AC:H/PR:N/UI:N/S:U/C:H/I:H/A:N` | 7.4 | Alta | pip-audit, Dependabot, Trivy, SBOM. Residual: vulnerabilidades aún sin publicar |
| H8 | XSS almacenado en motivo/nota | CWE-79 | `AV:N/AC:L/PR:L/UI:R/S:C/C:L/I:L/A:N` | 5.4 | Media | Autoescape + CSP; probado. Residual bajo |
| H9 | Enumeración de usuarios por mensajes o tiempos | CWE-204 | `AV:N/AC:L/PR:N/UI:N/S:U/C:L/I:N/A:N` | 5.3 | Media | Mensaje único y hash falso. Residual: el registro aún indica que un usuario existe |
| H10 | Almacenamiento débil de contraseñas ante robo de la BD | CWE-916 | `AV:N/AC:H/PR:H/UI:N/S:U/C:H/I:N/A:N` | 4.4 | Media | Argon2id. Residual bajo |

Los puntajes se calcularon con la biblioteca `cvss` (Python) a partir de cada vector.

## 3. Priorización (qué se corrige primero y por qué)
1. **H1 (IDOR)** y **H3 (mass assignment)**: con la URL pública, cualquiera puede probarlos sin herramientas especiales y exponen datos de salud o privilegios totales.
2. **H4 (SQLi)**: máxima severidad; se evita por diseño con el ORM.
3. **H2 (fuerza bruta)** y **H6 (sesión)**: protegen la entrada al sistema.
4. **H5 (CSRF)** y **H8 (XSS)**: abusan de usuarios autenticados.
5. **H7 (cadena de suministro)**: se automatiza en el pipeline.
6. **H9 y H10**: reducen información útil al atacante y el daño si se roba la base de datos.

Criterio: *exposición × impacto en datos de salud*, con prioridad a lo que un atacante externo puede explotar sin credenciales.
