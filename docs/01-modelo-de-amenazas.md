# Check 1 — Propuesta y modelo de amenazas

## 1. La aplicación
**MediCitas** es una aplicación web de práctica para gestionar citas médicas en una clínica ficticia de Panamá. Todos los datos son **ficticios**.

- **Propósito:** que pacientes soliciten y cancelen citas, que médicos atiendan y registren notas/resultados, y que un administrador gestione cuentas.
- **Tecnología:** Python 3.12 + Flask, SQLite, contenedor Docker, despliegue en Render, pipeline en GitHub Actions.

| Rol | Qué puede hacer | Qué NO puede hacer |
|---|---|---|
| Paciente | Crear cuenta, solicitar/cancelar **sus** citas, ver **sus** notas | Ver citas de otros, agregar notas, administrar |
| Médico | Ver **sus** citas, agregar notas/resultados a **sus** citas | Ver citas de otros médicos, solicitar citas, administrar |
| Administrador | Crear médicos, activar/desactivar cuentas | Ver datos clínicos (citas y notas), desactivarse a sí mismo |

**Datos que maneja:** credenciales, perfil (usuario, nombre, rol), citas (fecha, motivo) y notas/resultados médicos (dato sensible de salud).

## 2. Activos
| ID | Activo | Tipo | Criticidad | Por qué |
|---|---|---|---|---|
| A1 | Notas y motivos de cita | Dato | Alta | Información de salud; su fuga afecta la privacidad |
| A2 | Contraseñas (hash Argon2id) | Credencial | Alta | Su robo permite suplantar usuarios |
| A3 | `SECRET_KEY` de sesión | Secreto | Alta | Permite falsificar sesiones |
| A4 | Cuentas de administrador | Identidad | Alta | Control total de cuentas |
| A5 | Base de datos SQLite | Componente | Alta | Contiene A1 y A2 |
| A6 | Aplicación Flask (servicio web) | Componente | Media | Disponibilidad del servicio |
| A7 | Imagen de contenedor y SBOM en GHCR | Componente | Media | Integridad de lo que se despliega |
| A8 | Pipeline y secretos de CI (`SONAR_TOKEN`, Deploy Hook) | Credencial | Alta | Quien los controla puede desplegar código |
| A9 | Registros de seguridad (logs) | Dato | Media | Evidencia para detectar y investigar incidentes |

## 3. Diagrama de flujo de datos y fronteras de confianza
![DFD de MediCitas](img/dfd.png)

| Frontera | Separa | Qué cruza |
|---|---|---|
| F1 | Internet ↔ Proxy/TLS de Render | Todo el tráfico de usuarios (y atacantes) |
| F2 | Proxy de Render ↔ Contenedor | Peticiones HTTP internas |
| F3 | Aplicación ↔ Base de datos | Consultas del ORM |
| F4 | GitHub (pipeline) ↔ Render | Despliegue de la imagen aprobada |

## 4. Matriz STRIDE (15 amenazas)
Probabilidad (P) e Impacto (I) de 1 a 5; Riesgo = P × I. La columna *Mitigación* es la lista de tareas del Check 3 (ver `03-controles.md`).

| ID | STRIDE | Amenaza | Activo | P | I | Riesgo | Mitigación | Verificación |
|---|---|---|---|---|---|---|---|---|
| T01 | **S**poofing | Fuerza bruta o *credential stuffing* contra `/login` para suplantar usuarios | A2, A4 | 4 | 5 | 20 | Límite de 5 intentos/min por IP, Argon2id, mensajes genéricos, registro `login_fallido` | `test_limite_de_intentos_bloquea_al_sexto`; simulación en Check 7 |
| T02 | **S**poofing | Robo o fijación de sesión (cookie sin banderas) | A1, A4 | 3 | 5 | 15 | Cookie HttpOnly, Secure, SameSite=Lax; expiración 30 min; `session.clear()` al autenticar | `test_login_correcto_y_cookie_endurecida` |
| T03 | **S**poofing | Escalada de privilegios al registrarse enviando `rol=admin` | A4 | 3 | 5 | 15 | El rol lo fija el servidor, nunca el formulario | `test_registro_crea_siempre_paciente_aunque_envien_rol` |
| T04 | **T**ampering | Inyección SQL en login, citas o notas | A5 | 3 | 5 | 15 | ORM con consultas parametrizadas; validación de entradas | Revisión SAST + `test_crear_cita_valida_y_rechaza...` |
| T05 | **T**ampering | CSRF: un sitio externo hace que un usuario autenticado cancele citas o cree médicos | A1, A4 | 3 | 4 | 12 | Token CSRF en todos los formularios POST + SameSite=Lax | `test_login_sin_csrf_es_rechazado` |
| T06 | **T**ampering | Cambiar el `id` de la cita en la URL para modificar notas ajenas | A1 | 4 | 4 | 16 | Control de acceso por objeto (404 si no es tuya) | `test_idor_otro_medico_no_ve_ni_escribe_nota` |
| T07 | **R**epudiation | Un usuario niega haber cambiado una cuenta o una nota | A9 | 3 | 3 | 9 | Registro de eventos (`login_exitoso`, `nota_registrada`, `estado_cuenta_cambiado`) con usuario y rol | Revisión de logs en Check 7 |
| T08 | **R**epudiation | Falsificar líneas del log con saltos de línea para ocultar rastros (*log injection*) | A9 | 3 | 3 | 9 | `limpiar()` elimina `\r` y `\n`; nunca se registran claves | `test_clave_no_aparece_en_logs_y_se_limpia_el_usuario` |
| T09 | **I**nformation disclosure | IDOR: un paciente lee citas y notas de otro | A1 | 4 | 5 | 20 | Filtro por dueño en listados; 404 en objetos ajenos | `test_idor_otro_paciente_no_ve_la_cita` |
| T10 | **I**nformation disclosure | Enumeración de usuarios por mensajes o tiempos distintos en el login | A2 | 3 | 3 | 9 | Mensaje único y verificación contra hash falso | `test_mensaje_igual_si_usuario_no_existe_o_clave_mala` |
| T11 | **I**nformation disclosure | Errores con trazas, versiones o secretos en código | A3 | 3 | 4 | 12 | Páginas de error genéricas; secretos solo en variables de entorno; `debug` apagado | `test_errores_sin_detalles_internos` |
| T12 | **I**nformation disclosure | XSS almacenado en motivo/nota que roba la sesión de otro usuario | A1, A4 | 3 | 4 | 12 | Autoescape de Jinja, CSP `default-src 'self'`, cookie HttpOnly | `test_xss_se_escapa_en_la_vista` |
| T13 | **D**enial of service | Inundación de peticiones de login o registro | A6 | 3 | 3 | 9 | Límites por ruta; un solo worker con hilos; health check | Monitoreo y Check 7 |
| T14 | **E**levation of privilege | Un paciente accede a rutas de administración o de médico | A4 | 3 | 5 | 15 | `@rol_requerido` en el servidor, no solo ocultar botones | `test_paciente_no_entra_a_administracion` |
| T15 | **E**levation of privilege | Dependencia, acción o imagen comprometida en la cadena de suministro | A7, A8 | 3 | 5 | 15 | pip-audit, Dependabot, Trivy, acciones fijadas por SHA, SBOM, entorno `production` con aprobación | Pipeline (Check 5) |

**Cobertura:** S=3, T=3, R=2, I=4, D=1, E=2 (todas las categorías tienen al menos una amenaza).
