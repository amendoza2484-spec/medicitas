# Informe final — MediCitas

**Autor:** Augusto Mendoza · **Curso:** Aplicaciones Seguras (Maestría en Seguridad Informática, UTP) · **Prof.:** Juan Antonio Zamora Arosemena
**Repositorio:** https://github.com/amendoza2484-spec/medicitas · **URL pública:** https://medicitas-i3v4.onrender.com

## 1. Resumen de la aplicación
MediCitas gestiona citas médicas con tres roles: **paciente** (solicita y cancela sus citas), **médico** (ve las citas que se le asignan y agrega notas clínicas) y **administrador** (gestiona cuentas, sin acceso a datos clínicos). Flask + SQLAlchemy/SQLite, contenedor sin root, publicada en Render por HTTPS mediante un pipeline de GitHub Actions. **Todos los datos son ficticios.**

## 2. Decisiones de seguridad clave
| Decisión | Por qué |
|---|---|
| Argon2id para contraseñas | Resiste ataques de fuerza bruta offline (H10). |
| Control de acceso en servidor, por rol y por objeto (404 ante recurso ajeno) | Evita IDOR y escalada (H1, H3). |
| Rol fijado por el servidor en el registro | Evita asignación masiva. |
| CSRF + límite de intentos por IP **y por cuenta** | Mitiga CSRF y fuerza bruta (H2, H5); el límite por cuenta se añadió tras el incidente. |
| Cabeceras de seguridad y cookies HttpOnly/Secure/SameSite | Reduce XSS y robo de sesión. |
| Arranque fallido sin `SECRET_KEY` (fail-closed) | Nunca corre con configuración insegura. |
| Admin sin acceso a datos clínicos | Mínimo privilegio. |
| Pipeline con Quality Gate, Gitleaks, pip-audit, Trivy, SBOM y aprobación de despliegue | Cadena de suministro controlada (OWASP A03). |
| Instalación de dependencias con hashes y solo binarios | Corrige los 6 hallazgos de SonarQube (Check 4). |

## 3. Qué se encontró y se corrigió durante la operación
1. **SonarQube** reportó 6 incidencias de cadena de suministro (`pip install` sin hashes ni `--only-binary`). Corregidas en el PR #6.
2. **Incidente simulado:** el límite de intentos por IP no frenó una fuerza bruta en producción, porque Render presenta a la aplicación varias IP internas rotativas. Corregido con un límite por cuenta (PR #7) y verificado en producción (5 × 401, luego 429).
3. **Operación:** error de permisos de gunicorn al arrancar como usuario sin privilegios; se desactivó su socket de control.

## 4. Riesgos abiertos y cómo se tratarían
| Riesgo | Tratamiento |
|---|---|
| La app no conoce la IP real del cliente detrás de Render | Identificar la cabecera confiable del proxy de Render y registrarla; mientras, el límite por cuenta protege. |
| Un atacante puede bloquear 1 minuto una cuenta ajena | Aceptado; mejorar con bloqueo progresivo y aviso al titular. |
| Límites en memoria: no se comparten entre réplicas | Redis si se escala a más de un proceso. |
| SQLite efímera en Render Free (datos se pierden al reiniciar) | PostgreSQL gestionado en producción real. |
| Sin MFA | TOTP para médicos y administradores. |
| Sin alerta automática ante `limite_intentos` | Enviar correo o mensaje de Teams desde un job de monitoreo. |
| Trabajo individual: nadie más revisa los cambios | En un equipo, aprobación obligatoria de otro integrante y revisión por `CODEOWNERS`. |
| Plan gratuito se duerme (~50 s de arranque) | Aceptable para demo; plan de pago en producción. |
| Actualizaciones de Dependabot pendientes (saltos de versión mayor) | Probar en ramas y fusionar con el pipeline en verde. |

## 5. Lecciones del uso de IA
- La IA acelera el esqueleto, las pruebas y la documentación, pero **se equivocó de forma verificable** (ver `USO_DE_IA.md`): un script de simulación sin `Referer`, un límite de intentos que no funcionaba detrás de un proxy y suposiciones sobre quién puede aprobar los cambios.
- Los controles automáticos (Sonar, Gitleaks, pip-audit, Trivy) y las pruebas en producción detectaron lo que la IA no anticipó; por eso no se debilitan ni se saltan.
- Una prueba automática solo vale si **falla sin la corrección**: se comprobó con la del límite por cuenta.
- Entender cada línea es indispensable: la IA puede proponer código que parece correcto pero no cumple el modelo de amenazas del entorno real.

## 6. Contribuciones
| Integrante | Contribución |
|---|---|
| Augusto Mendoza | Todo el proyecto: diseño y modelo de amenazas, código, pipeline, configuración de GitHub/SonarQube/Render, despliegue, simulación y respuesta al incidente, documentación y defensa. Trabajo individual autorizado por el profesor. |

## 7. Enlaces de evidencia
| Check | Evidencia |
|---|---|
| 1 | `docs/01-modelo-de-amenazas.md` |
| 2 | `docs/02-analisis-de-vulnerabilidades.md` |
| 3 | `docs/03-controles.md` y `USO_DE_IA.md` |
| 4 | https://sonarcloud.io/project/overview?id=amendoza2484-spec_medicitas · `docs/04-sast.md` |
| 5 | `docs/05-cicd.md` · https://github.com/amendoza2484-spec/medicitas/actions/runs/51232833086 · https://github.com/amendoza2484-spec/medicitas/pull/6 |
| 6 | https://medicitas-i3v4.onrender.com · `docs/06-nube.md` |
| 7 | https://github.com/amendoza2484-spec/medicitas/actions/runs/51228756871 · `docs/07-incidente.md` |
| 8 | Este informe · presentación: [presentacion.pdf](presentacion.pdf) |
