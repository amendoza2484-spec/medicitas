# Check 4 — Análisis estático (SAST) con SonarQube Cloud

**Proyecto en SonarQube Cloud (público):** `REEMPLAZAR_URL_SONAR`

## 1. Configuración
- Proyecto conectado al repositorio de GitHub; análisis ejecutado por el job `sast` del pipeline.
- `-Dsonar.qualitygate.wait=true`: si el Quality Gate falla, el job falla y el cambio no avanza.
- Cobertura: `pytest --cov` genera `coverage.xml` (el Quality Gate exige ≥ 80 % en código nuevo).
- **Quality Gate:** `Sonar way` en verde (captura en `evidencias/`).

## 2. Triage de Security Hotspots
> COMPLETAR con el resultado real del análisis. Una fila por hotspot.

| Hotspot | Archivo y línea | Decisión (Fixed / Safe) | Justificación |
|---|---|---|---|
| COMPLETAR | | | |

## 3. Hallazgos corregidos (antes y después)
> COMPLETAR con **3 hallazgos reales** que SonarQube haya reportado en este repositorio.

### Hallazgo 1 — COMPLETAR
- **Regla / severidad:**
- **Antes:** (código y enlace al issue)
- **Después:** (código corregido y commit)

### Hallazgo 2 — COMPLETAR
### Hallazgo 3 — COMPLETAR
