"""
Módulo de seguridad para Almacén PINFRA
- Rate Limiting
- CSRF Protection
- Input Validation
"""

import logging
from functools import wraps
from datetime import datetime, timedelta
from collections import defaultdict

from flask import request, jsonify

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Rate limiter simple basado en diccionario en memoria.
    Limitaciones: Solo funciona en servidor único.
    Para múltiples servidores, usar Redis.
    """

    def __init__(self):
        # {ip: {endpoint: [timestamps]}}
        self.requests = defaultdict(lambda: defaultdict(list))

    def is_allowed(
        self, ip: str, endpoint: str, max_requests: int, window_seconds: int
    ) -> bool:
        """
        Verifica si se permite hacer una request

        Args:
            ip: Dirección IP del cliente
            endpoint: Ruta del endpoint
            max_requests: Número máximo de requests permitidas
            window_seconds: Ventana de tiempo en segundos

        Returns:
            True si se permite, False si se excedió el límite
        """
        now = datetime.utcnow()
        cutoff_time = now - timedelta(seconds=window_seconds)

        # Limpiar requests antiguas
        self.requests[ip][endpoint] = [
            ts for ts in self.requests[ip][endpoint] if ts > cutoff_time
        ]

        # Verificar límite
        if len(self.requests[ip][endpoint]) >= max_requests:
            return False

        # Agregar nueva request
        self.requests[ip][endpoint].append(now)
        return True

    def cleanup_old_entries(self, hours: int = 24):
        """Limpiar entradas antiguas para evitar memory leak"""
        now = datetime.utcnow()
        cutoff_time = now - timedelta(hours=hours)

        for ip in list(self.requests.keys()):
            for endpoint in list(self.requests[ip].keys()):
                self.requests[ip][endpoint] = [
                    ts for ts in self.requests[ip][endpoint] if ts > cutoff_time
                ]
                if not self.requests[ip][endpoint]:
                    del self.requests[ip][endpoint]

            if not self.requests[ip]:
                del self.requests[ip]

    def reset(self):
        """Resetear todos los contadores (para testing)"""
        self.requests.clear()


# Instancia global del rate limiter
rate_limiter = RateLimiter()


def rate_limit(max_requests: int = 60, window_seconds: int = 60):
    """
    Decorador para rate limiting en endpoints

    Args:
        max_requests: Número máximo de requests en la ventana
        window_seconds: Tamaño de la ventana en segundos

    Ejemplo:
        @api.route('/api/login', methods=['POST'])
        @rate_limit(max_requests=5, window_seconds=60)
        def login():
            pass
    """

    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            ip = request.remote_addr
            endpoint = request.endpoint

            if not rate_limiter.is_allowed(ip, endpoint, max_requests, window_seconds):
                logger.warning(
                    f"Rate limit exceeded for IP {ip} on endpoint {endpoint}"
                )
                return (
                    jsonify(
                        {
                            "error": "Demasiadas solicitudes",
                            "message": f"Máximo {max_requests} solicitudes por {window_seconds} segundos",
                        }
                    ),
                    429,
                )

            return f(*args, **kwargs)

        return decorated_function

    return decorator


def validate_email(email: str) -> bool:
    """Validación básica de email"""
    import re

    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validar contraseña

    Requisitos:
    - Mínimo 8 caracteres
    - Al menos 1 mayúscula
    - Al menos 1 minúscula
    - Al menos 1 número

    Returns:
        (is_valid, error_message)
    """
    if len(password) < 8:
        return False, "Contraseña debe tener al menos 8 caracteres"

    if not any(c.isupper() for c in password):
        return False, "Contraseña debe contener al menos 1 mayúscula"

    if not any(c.islower() for c in password):
        return False, "Contraseña debe contener al menos 1 minúscula"

    if not any(c.isdigit() for c in password):
        return False, "Contraseña debe contener al menos 1 número"

    return True, ""


def sanitize_input(input_string: str, max_length: int = 255) -> str:
    """
    Sanitizar entrada de usuario

    Args:
        input_string: String a sanitizar
        max_length: Longitud máxima permitida

    Returns:
        String sanitizado
    """
    if not isinstance(input_string, str):
        return ""

    # Limitar longitud
    sanitized = input_string[:max_length]

    # Remover caracteres peligrosos
    dangerous_chars = ["<", ">", '"', "'", "&", "%", "$", "#", "!", ";"]
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, "")

    return sanitized.strip()


def setup_csrf_token(app):
    """
    Configurar tokens CSRF en la aplicación

    Uso:
        setup_csrf_token(app)
    """
    try:
        from flask_wtf.csrf import CSRFProtect

        csrf = CSRFProtect(app)
        logger.info("[OK] CSRF Protection configurado correctamente")
        return csrf

    except ImportError:
        logger.warning("Flask-WTF no está instalado. CSRF protection deshabilitado.")
        return None


def get_client_ip(request):
    """
    Obtener la IP real del cliente (considerando proxies)

    Returns:
        IP address string
    """
    if request.headers.get("X-Forwarded-For"):
        return request.headers.get("X-Forwarded-For").split(",")[0].strip()
    elif request.headers.get("X-Real-IP"):
        return request.headers.get("X-Real-IP")
    else:
        return request.remote_addr
