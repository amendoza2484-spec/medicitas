FROM python:3.12-slim

# Parches de seguridad del sistema operativo (Trivy exige 0 CRITICAL/HIGH corregibles)
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

# Usuario sin privilegios: si comprometen la app, no son root
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin app
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --require-hashes --only-binary=:all: -r requirements.txt

COPY app ./app
COPY wsgi.py .

# La base de datos de práctica (datos ficticios) vive en /tmp: se recrea en cada arranque
ENV DATABASE_URL=sqlite:////tmp/medicitas.db \
    PYTHONUNBUFFERED=1
USER 10001
EXPOSE 8000

# Un solo worker: el límite de intentos se guarda en memoria del proceso
CMD ["sh", "-c", "exec gunicorn --no-control-socket --bind 0.0.0.0:${PORT:-8000} --workers 1 --threads 4 --access-logfile - wsgi:app"]
