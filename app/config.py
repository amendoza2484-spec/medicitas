import os
from datetime import timedelta


class Config:
    # Los secretos vienen SOLO de variables de entorno (nunca del código)
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///medicitas.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Cookie de sesión endurecida
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "1") == "1"
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=30)

    WTF_CSRF_TIME_LIMIT = 3600
    RATELIMIT_STORAGE_URI = "memory://"
    LIMITE_LOGIN = "5 per minute"
    LIMITE_REGISTRO = "10 per hour"
    PROXIES_CONFIABLES = int(os.environ.get("PROXIES_CONFIABLES", "1"))
