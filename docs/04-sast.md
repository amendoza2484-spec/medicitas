# Check 4 — Análisis estático (SAST) con SonarQube Cloud

**Proyecto en SonarQube Cloud (público):** https://sonarcloud.io/project/overview?id=amendoza2484-spec_medicitas
**Repositorio:** https://github.com/amendoza2484-spec/medicitas

## 1. Configuración
- Proyecto conectado al repositorio de GitHub; análisis ejecutado por el job `sast` del pipeline (no por el análisis automático, que se desactivó porque no mide cobertura).
- `-Dsonar.qualitygate.wait=true`: si el Quality Gate falla, el job falla y el cambio no avanza; el ruleset de `main` exige ese check.
- Cobertura: `pytest --cov` genera `coverage.xml`. Resultado en `main`: **96,8 %** (Quality Gate `Sonar way` exige ≥ 80 % en código nuevo).
- Alcance del análisis (`sonar.sources=app,.github,Dockerfile`): código Python, workflows de GitHub Actions y Dockerfile.
- **Quality Gate:** `Sonar way` en **Passed** en `main` y en todos los pull requests (captura `evidencias/06-sonar-quality-gate.png`).

## 2. Triage de Security Hotspots
SonarQube Cloud informa **0 Security Hotspots** en `main` ("100 % Security hotspots reviewed"; captura `evidencias/06-sonar-quality-gate.png`). En esta versión de la plataforma el concepto de *hotspot* está marcado como obsoleto y esos hallazgos se muestran como *issues de seguridad* en la pestaña Issues; por eso el triage real está en la sección 3. No quedan hotspots por revisar ni marcados como "Safe".

## 3. Hallazgos corregidos (antes y después)
El primer análisis del repositorio (commit inicial) reportó **6 incidencias de seguridad de severidad media**, resultado de dos reglas aplicadas a las tres instrucciones `pip install` del proyecto (dos en `.github/workflows/pipeline.yml` y una en el `Dockerfile`). Captura del "antes": `evidencias/07-sonar-issues-antes.png`.

| # | Regla | Dónde | Estado final |
|---|---|---|---|
| 1 | *Omitting "--only-binary :all:" can lead to the execution of setup scripts* (CWE) | `pipeline.yml` job `sast` | Corregido |
| 2 | *Omitting "--only-binary :all:" …* | `pipeline.yml` job `dependencias` | Corregido |
| 3 | *Omitting "--only-binary :all:" …* | `Dockerfile` | Corregido |
| 4 | *Using dependencies without locking resolved versions is security-sensitive* | `pipeline.yml` job `sast` | Corregido |
| 5 | *Using dependencies without locking resolved versions …* | `pipeline.yml` job `dependencias` | Corregido |
| 6 | *Using dependencies without locking resolved versions …* | `Dockerfile` | Corregido |

### Por qué importan
- **Sin `--only-binary`:** si un paquete solo existe como código fuente, pip ejecuta su `setup.py` durante la instalación, es decir, código de terceros con los permisos del pipeline o del build de la imagen.
- **Sin versiones/hashes bloqueados:** un paquete alterado en el índice (o una versión nueva maliciosa) se instalaría sin que nadie lo detecte.

### Antes
```text
pip install -r requirements-dev.txt          # pipeline.yml, job sast
pip install pip-audit                        # pipeline.yml, job dependencias (ni siquiera fijaba versión)
RUN pip install --no-cache-dir -r requirements.txt   # Dockerfile
```

### Después (pull request #6, commit `92eef97`, fusionado como `6a1adca`)
```text
pip install --require-hashes --only-binary=:all: -r requirements-dev.txt
pip install --require-hashes --only-binary=:all: -r requirements-audit.txt
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements.txt
```
- Los `requirements*.txt` se generan con hashes SHA-256 a partir de `requirements.in`, `requirements-dev.in` y `requirements-audit.in` (`uv pip compile --generate-hashes`), incluidas las dependencias transitivas.
- Verificación: 28 pruebas pasan, cobertura 97 %, `pip-audit` sin vulnerabilidades, Quality Gate en verde en el PR y en `main`.
- Pull request: https://github.com/amendoza2484-spec/medicitas/pull/6 · Ejecución: https://github.com/amendoza2484-spec/medicitas/actions/runs/51224772365
- Captura del "después": `evidencias/08-sonar-issues-despues.png` (0 incidencias abiertas).

## 4. Resultado
| Métrica en `main` | Valor |
|---|---|
| Quality Gate | Passed |
| Incidencias abiertas | 0 |
| Security Hotspots por revisar | 0 |
| Cobertura | 96,8 % |
| Duplicación | 0,0 % |

## 5. Limitaciones
- SAST no ve fallos de lógica de negocio ni de configuración en producción; por eso se complementa con pruebas de autorización, análisis de dependencias, escaneo de imagen y el monitoreo del Check 7.
