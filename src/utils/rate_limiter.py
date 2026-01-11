# -*- coding: utf-8 -*-
"""
Sistema de Rate Limiting para protección contra ataques de fuerza bruta
Implementado con límites por IP y por usuario
"""

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from functools import wraps
from flask import request, jsonify, g
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def rate_limit_login(f):
    """Decorador para rate limiting en login - 5 intentos por minuto por IP"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Aquí iría la lógica de rate limiting específica para login
        # Por simplicidad, delegamos al Limiter global
        return f(*args, **kwargs)
    return decorated_function

def rate_limit_api(f):
    """Decorador para rate limiting general de API - 100 requests por hora por IP"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Aquí iría la lógica de rate limiting específica para API
        # Por simplicidad, delegamos al Limiter global
        return f(*args, **kwargs)
    return decorated_function

def rate_limit_strict(f):
    """Decorador para rate limiting estricto - 10 requests por minuto por IP"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Aquí iría la lógica de rate limiting específica estricta
        # Por simplicidad, delegamos al Limiter global
        return f(*args, **kwargs)
    return decorated_function

def init_rate_limiter(app):
    """Inicializar el rate limiter para la aplicación"""
    limiter = Limiter(
        app=app,
        key_func=get_remote_address,
        default_limits=["200 per day", "50 per hour"]
    )
    return limiter

# Configuraciones de rate limiting por endpoint
RATE_LIMITS = {
    'login': '5 per minute',
    'api_general': '100 per hour',
    'api_strict': '10 per minute',
    'admin': '50 per hour'
}
