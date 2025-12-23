"""
Validadores comunes para la aplicación
Almacén PINFRA v2.0
"""
import re
from flask import jsonify
from datetime import datetime


def validate_email(email):
    """Validar formato de email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validar fortaleza de contraseña"""
    if len(password) < 8:
        return False, "La contraseña debe tener al menos 8 caracteres"
    
    if not re.search(r'[A-Z]', password):
        return False, "La contraseña debe contener al menos una letra mayúscula"
    
    if not re.search(r'[a-z]', password):
        return False, "La contraseña debe contener al menos una letra minúscula"
    
    if not re.search(r'[0-9]', password):
        return False, "La contraseña debe contener al menos un número"
    
    return True, "Contraseña válida"


def validate_required_fields(data, required_fields):
    """Validar campos requeridos"""
    missing = []
    for field in required_fields:
        if field not in data or not data[field]:
            missing.append(field)
    
    if missing:
        return False, f"Campos requeridos faltantes: {', '.join(missing)}"
    
    return True, "Campos válidos"


def validate_numeric(value, min_val=None, max_val=None):
    """Validar valor numérico"""
    try:
        num = float(value)
        if min_val is not None and num < min_val:
            return False, f"El valor debe ser mayor o igual a {min_val}"
        if max_val is not None and num > max_val:
            return False, f"El valor debe ser menor o igual a {max_val}"
        return True, num
    except (ValueError, TypeError):
        return False, "El valor debe ser numérico"


def validate_date(date_str, format='%Y-%m-%d'):
    """Validar formato de fecha"""
    try:
        datetime.strptime(date_str, format)
        return True, "Fecha válida"
    except ValueError:
        return False, f"Formato de fecha inválido. Use {format}"


def create_error_response(message, status_code=400):
    """Crear respuesta de error estándar"""
    return jsonify({
        'success': False,
        'error': message,
        'timestamp': datetime.utcnow().isoformat()
    }), status_code


def create_success_response(data=None, message="Operación exitosa"):
    """Crear respuesta de éxito estándar"""
    response = {
        'success': True,
        'message': message,
        'timestamp': datetime.utcnow().isoformat()
    }
    if data:
        response['data'] = data
    return jsonify(response), 200