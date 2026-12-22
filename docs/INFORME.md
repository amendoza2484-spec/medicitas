# Informe final — MediCitas

**Autor:** Augusto Mendoza · **Curso:** Aplicaciones Seguras · **Prof.:** Juan Antonio Zamora Arosemena

## 1. Resumen de la aplicación
MediCitas gestiona citas médicas con tres roles (paciente, médico, administrador) y datos ficticios.
Flask + SQLAlchemy/SQLite, contenedor no-root, publicada en Render con HTTPS mediante un pipeline de GitHub Actions.

## 2. Decisiones de seguridad clave
| Decisión | Por qué |
|---|---|
| Argon2id para contraseñas | Resiste ataques de fuerza bruta offline (H10). |
| Control de acceso en servidor, por rol y por objeto (404 ante recurso ajeno) | Evita IDOR y escalada (H1, H3). |
| Rol fijado por el servidor en el registro | Evita asignación masiva. |
| CSRF + límite de 5 intentos/min en login | Mitiga CSRF y fuerza bruta (H2, H5). |
| Cabeceras de seguridad, cookies HttpOnly/Secure/SameSite | Reduce XSS y robo de sesión. |
| Arranque fallido sin `SECRET_KEY` (fail-closed) | Nunca corre con configuración insegura. |
| Admin sin acceso a datos clínicos | Mínimo privilegio. |
| Pipeline con Quality Gate, Gitleaks, pip-audit, Trivy, SBOM y aprobación de despliegue | Cadena de suministro controlada (A03). |

## 3. Riesgos abiertos y cómo se tratarían
- **Limitador en memoria**: con varias réplicas no sería consistente → usar Redis.
- **SQLite efímera en Render Free**: datos se pierden al reiniciar → PostgreSQL gestionado.
- **Sin MFA**: añadir TOTP para médicos y administradores.
- **Revisión por pares ausente** (trabajo individual): en un equipo real se exigiría aprobación de otro integrante.
- **Plan gratuito duerme** (~50 s de arranque): aceptable en demo, no en producción.

## 4. Lecciones del uso de IA
- La IA acelera el esqueleto y la documentación, pero **cometió errores verificables** (ver `USO_DE_IA.md`): pruebas frágiles, supuestos sobre aprobaciones.
- Los controles automáticos (Gitleaks, Sonar, pip-audit) detectan lo que la IA no anticipa; por eso no se debilitan.
- Entender cada línea es indispensable: la IA puede proponer código que parece correcto pero no cumple el modelo de amenazas.
- COMPLETAR: lección personal tras el despliegue y la simulación del incidente.

## 5. Contribuciones
| Integrante | Contribución |
|---|---|
| Augusto Mendoza | Todo el proyecto (diseño, código, pipeline, documentación, despliegue, incidente, defensa). Trabajo individual autorizado por el profesor. |

## 6. Enlaces de evidencia
- Repositorio: COMPLETAR · Sonar: COMPLETAR · GHCR: COMPLETAR · URL pública: COMPLETAR · Presentación: COMPLETAR
