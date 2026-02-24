"""
Rate limiting y validación de MIME types para endpoints críticos.
Protege contra abuso de recursos y uploads inválidos.
"""

from flask import request, jsonify
from functools import wraps
from datetime import datetime, timedelta
from collections import defaultdict
import os


class RateLimiter:
    """Rate limiter para endpoints de exportación."""

    def __init__(self, max_requests=10, window_seconds=3600):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)

    def is_allowed(self, identifier):
        """Verifica si la solicitud está dentro del límite."""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)

        # Limpiar solicitudes antiguas
        self.requests[identifier] = [
            req_time
            for req_time in self.requests[identifier]
            if req_time > window_start
        ]

        # Verificar límite
        if len(self.requests[identifier]) >= self.max_requests:
            return False

        # Registrar nueva solicitud
        self.requests[identifier].append(now)
        return True

    def get_remaining(self, identifier):
        """Obtiene solicitudes restantes."""
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=self.window_seconds)

        self.requests[identifier] = [
            req_time
            for req_time in self.requests[identifier]
            if req_time > window_start
        ]

        return max(0, self.max_requests - len(self.requests[identifier]))


# Instancias globales de rate limiters
export_limiter = RateLimiter(max_requests=30, window_seconds=3600)  # 30 por hora
upload_limiter = RateLimiter(max_requests=20, window_seconds=3600)  # 20 por hora


def rate_limit_export(f):
    """Decorador para rate limiting en endpoints de exportación."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = request.headers.get("X-User-ID", request.remote_addr)

        if not export_limiter.is_allowed(user_id):
            remaining = export_limiter.get_remaining(user_id)
            return (
                jsonify(
                    {
                        "error": "Demasiadas solicitudes de exportación",
                        "message": "Límite de 30 exportaciones por hora alcanzado",
                        "retry_after": 3600,
                        "remaining": remaining,
                    }
                ),
                429,
            )

        response = f(*args, **kwargs)
        remaining = export_limiter.get_remaining(user_id)

        if isinstance(response, tuple):
            headers = response[1] if len(response) > 1 else {}
            headers["X-RateLimit-Remaining"] = str(remaining)
            headers["X-RateLimit-Limit"] = "30"
            headers["X-RateLimit-Reset"] = str(
                int((datetime.utcnow() + timedelta(hours=1)).timestamp())
            )
            return response[0], response[1] if len(response) > 1 else 200, headers

        return response

    return decorated_function


def rate_limit_upload(f):
    """Decorador para rate limiting en file uploads."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = request.headers.get("X-User-ID", request.remote_addr)

        if not upload_limiter.is_allowed(user_id):
            return (
                jsonify(
                    {
                        "error": "Demasiados uploads",
                        "message": "Límite de 20 uploads por hora alcanzado",
                        "retry_after": 3600,
                    }
                ),
                429,
            )

        return f(*args, **kwargs)

    return decorated_function


# MIME types permitidos por tipo de archivo
MIME_TYPES_PERMITIDOS = {
    "pdf": ["application/pdf"],
    "excel": [
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel",
    ],
    "csv": ["text/csv", "text/plain"],
    "image": ["image/jpeg", "image/png", "image/gif", "image/webp"],
    "documento": [
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
    ],
}

# Extensiones de archivo permitidas
EXTENSIONES_PERMITIDAS = {
    "pdf": [".pdf"],
    "excel": [".xlsx", ".xls"],
    "csv": [".csv"],
    "image": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
    "documento": [".doc", ".docx", ".txt"],
}


def validar_mime_type(file, tipo_esperado):
    """
    Valida que el archivo tenga el MIME type correcto.

    Args:
        file: Objeto de archivo FileStorage de Flask
        tipo_esperado: Tipo esperado ('pdf', 'excel', 'csv', 'image', 'documento')

    Returns:
        tuple: (es_valido, mensaje)
    """
    if not file:
        return False, "No hay archivo"

    if tipo_esperado not in MIME_TYPES_PERMITIDOS:
        return False, f"Tipo desconocido: {tipo_esperado}"

    # Validar extensión
    if "." not in file.filename:
        return False, "El archivo no tiene extensión"

    extension = "." + file.filename.rsplit(".", 1)[1].lower()
    if extension not in EXTENSIONES_PERMITIDAS[tipo_esperado]:
        exts = ", ".join(EXTENSIONES_PERMITIDAS[tipo_esperado])
        return False, f"Extensión no permitida. Use: {exts}"

    # Validar MIME type
    mime_type = file.content_type or "application/octet-stream"
    if mime_type not in MIME_TYPES_PERMITIDOS[tipo_esperado]:
        tipos = ", ".join(MIME_TYPES_PERMITIDOS[tipo_esperado])
        return False, f"Tipo MIME inválido: {mime_type}. Use: {tipos}"

    return True, "Validación exitosa"


def validar_tamaño_archivo(file, max_mb=100):
    """
    Valida que el archivo no exceda el tamaño máximo.

    Args:
        file: Objeto de archivo FileStorage de Flask
        max_mb: Tamaño máximo en MB

    Returns:
        tuple: (es_valido, mensaje)
    """
    if not file:
        return False, "No hay archivo"

    # Obtener tamaño
    file.seek(0, os.SEEK_END)
    tamaño_bytes = file.tell()
    file.seek(0)  # Rewind

    tamaño_mb = tamaño_bytes / (1024 * 1024)

    if tamaño_mb > max_mb:
        return (
            False,
            f"Archivo demasiado grande: {tamaño_mb:.2f}MB (máximo: {max_mb}MB)",
        )

    return True, "Tamaño válido"


def validar_contenido_archivo(file, tipo_esperado):
    """
    Valida el contenido del archivo para detectar ataques.

    Args:
        file: Objeto de archivo FileStorage de Flask
        tipo_esperado: Tipo esperado del archivo

    Returns:
        tuple: (es_valido, mensaje)
    """
    contenido = file.read(1024)  # Leer primeros 1024 bytes
    file.seek(0)  # Rewind

    # Firmas mágicas (magic bytes)
    if tipo_esperado == "pdf":
        if not contenido.startswith(b"%PDF"):
            return False, "Archivo PDF inválido (firma mágica no encontrada)"

    elif tipo_esperado == "excel":
        # XLSX es ZIP, debe empezar con PK
        if not contenido.startswith(b"PK"):
            return False, "Archivo Excel inválido"

    elif tipo_esperado == "image":
        valid_headers = {b"\xff\xd8\xff": "JPEG", b"\x89PNG": "PNG", b"GIF8": "GIF"}

        valid = any(contenido.startswith(h) for h in valid_headers.keys())
        if not valid:
            return False, "Archivo de imagen inválido"

    return True, "Contenido válido"


def autorizar_exportacion(f):
    """Decorador que verifica permisos de exportación."""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Verificar permiso de usuario
        user_permisos = request.headers.get("X-User-Permisos", "").split(",")

        if "exportar" not in user_permisos and "admin" not in user_permisos:
            return (
                jsonify(
                    {
                        "error": "No autorizado",
                        "message": "No tienes permiso para exportar reportes",
                    }
                ),
                403,
            )

        return f(*args, **kwargs)

    return decorated_function
