"""
Manejo centralizado de respuestas API
Garantiza consistencia en todas las respuestas del sistema
"""
from flask import jsonify
from typing import Any, Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class APIResponse:
    """Clase para estandarizar todas las respuestas de la API"""
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "OK",
        status: int = 200,
        meta: Optional[Dict] = None
    ) -> Tuple[dict, int]:
        """
        Respuesta exitosa estandarizada
        
        Args:
            data: Datos a retornar
            message: Mensaje de éxito
            status: Código HTTP (default 200)
            meta: Metadatos adicionales (pagination, etc)
        """
        response = {
            'success': True,
            'message': message,
            'status': status,
            'data': data
        }
        
        if meta:
            response['meta'] = meta
            
        logger.info(f"[OK] SUCCESS: {message} (status={status})")
        return jsonify(response), status
    
    @staticmethod
    def error(
        message: str,
        status: int = 400,
        details: Optional[Any] = None,
        error_code: Optional[str] = None
    ) -> Tuple[dict, int]:
        """
        Respuesta de error estandarizada
        
        Args:
            message: Mensaje de error
            status: Código HTTP (default 400)
            details: Detalles adicionales del error
            error_code: Código de error interno
        """
        response = {
            'success': False,
            'message': message,
            'status': status,
            'error_code': error_code or f'ERR_{status}'
        }
        
        if details:
            response['details'] = details
            
        logger.error(f"[ERROR] ERROR: {message} (status={status}, code={error_code})")
        return jsonify(response), status
    
    @staticmethod
    def created(
        data: Any = None,
        message: str = "Recurso creado exitosamente"
    ) -> Tuple[dict, int]:
        """Respuesta para recursos creados (201)"""
        return APIResponse.success(data, message, 201)
    
    @staticmethod
    def no_content() -> Tuple[dict, int]:
        """Respuesta para operaciones sin contenido (204)"""
        logger.info("[OK] NO CONTENT")
        return jsonify({}), 204
    
    @staticmethod
    def bad_request(
        message: str = "Solicitud inválida",
        details: Optional[Any] = None
    ) -> Tuple[dict, int]:
        """Error de solicitud malformada (400)"""
        return APIResponse.error(message, 400, details, 'BAD_REQUEST')
    
    @staticmethod
    def unauthorized(
        message: str = "No autorizado"
    ) -> Tuple[dict, int]:
        """Error de autenticación (401)"""
        return APIResponse.error(message, 401, None, 'UNAUTHORIZED')
    
    @staticmethod
    def forbidden(
        message: str = "Acceso denegado"
    ) -> Tuple[dict, int]:
        """Error de permiso insuficiente (403)"""
        return APIResponse.error(message, 403, None, 'FORBIDDEN')
    
    @staticmethod
    def not_found(
        message: str = "Recurso no encontrado"
    ) -> Tuple[dict, int]:
        """Error de recurso no encontrado (404)"""
        return APIResponse.error(message, 404, None, 'NOT_FOUND')
    
    @staticmethod
    def conflict(
        message: str = "Conflicto con recurso existente",
        details: Optional[Any] = None
    ) -> Tuple[dict, int]:
        """Error de conflicto (409)"""
        return APIResponse.error(message, 409, details, 'CONFLICT')
    
    @staticmethod
    def server_error(
        message: str = "Error interno del servidor",
        details: Optional[Any] = None
    ) -> Tuple[dict, int]:
        """Error del servidor (500)"""
        return APIResponse.error(message, 500, details, 'SERVER_ERROR')
    
    @staticmethod
    def validation_error(
        errors: Dict[str, List[str]]
    ) -> Tuple[dict, int]:
        """Error de validación con detalles"""
        message = "Errores de validación"
        return APIResponse.error(message, 422, errors, 'VALIDATION_ERROR')
    
    @staticmethod
    def rate_limit(
        message: str = "Demasiadas solicitudes"
    ) -> Tuple[dict, int]:
        """Error de límite de tasa (429)"""
        return APIResponse.error(message, 429, None, 'RATE_LIMIT')


# Alias para facilitar importación
OK = APIResponse.success
ERR = APIResponse.error
