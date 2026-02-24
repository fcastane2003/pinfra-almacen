"""

Configuraci├│n de la aplicaci├│n Flask

Almac├®n PINFRA v2.0

"""

import os

from datetime import timedelta


# Obtener la ruta del directorio base

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(BASE_DIR, "instance", "almacen_pinfra.db")


# Asegurar que el directorio de base de datos existe

os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)


class Config:
    """Configuraci├│n base"""

    # Flask

    SECRET_KEY = os.getenv("SECRET_KEY", "almacen-pinfra-secret-key-2024-dev")

    DEBUG = False

    # Base de Datos

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt-almacen-pinfra-2024")

    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)

    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    JWT_TOKEN_LOCATION = [
        "headers",
        "query_string",
        "json",
    ]  # Aceptar en header, query string y JSON body

    JWT_QUERY_STRING_NAME = "token"  # Nombre del par├ímetro: ?token=...

    JWT_HEADER_NAME = "Authorization"

    JWT_HEADER_TYPE = "Bearer"

    # CORS

    CORS_ORIGINS = ["*"]

    # Sesiones

    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)

    SESSION_COOKIE_SECURE = False  # True en producci├│n con HTTPS

    SESSION_COOKIE_HTTPONLY = True

    SESSION_COOKIE_SAMESITE = "Lax"

    # Upload de archivos

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

    UPLOAD_FOLDER = "uploads"

    # Paginaci├│n

    ITEMS_PER_PAGE = 20

    # Logging

    LOG_LEVEL = "INFO"


class DevelopmentConfig(Config):
    """Configuraci├│n de desarrollo"""

    DEBUG = True

    TESTING = False

    LOG_LEVEL = "DEBUG"

    WTF_CSRF_ENABLED = False  # Deshabilitado para desarrollo API-first

    TEMPLATES_AUTO_RELOAD = True  # Recargar templates autom├íticamente

    SEND_FILE_MAX_AGE_DEFAULT = 0  # Sin cache para archivos est├íticos


class ProductionConfig(Config):
    """Configuraci├│n de producci├│n"""

    DEBUG = False

    TESTING = False

    SESSION_COOKIE_SECURE = True

    LOG_LEVEL = "WARNING"


class TestingConfig(Config):
    """Configuraci├│n para testing"""

    TESTING = True

    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"

    WTF_CSRF_ENABLED = False


# Seleccionar configuraci├│n seg├║n ambiente

config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig,
}


def get_config(env=None):
    """Obtener configuraci├│n seg├║n ambiente"""

    if env is None:

        env = os.getenv("FLASK_ENV", "development")

    return config.get(env, config["default"])
