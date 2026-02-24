"""
Manejo centralizado de errores
"""
from flask import jsonify
import logging

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    """Registrar handlers de error globales"""
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'error': 'Solicitud inválida',
            'message': str(error)
        }), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'error': 'No autorizado',
            'message': 'Credenciales inválidas o token expirado'
        }), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'error': 'Acceso denegado',
            'message': 'No tiene permisos para acceder a este recurso'
        }), 403
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'error': 'No encontrado',
            'message': 'El recurso solicitado no existe'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        # Log del error para debugging
        logger.error(f'[ERROR] ERROR 500: {str(error)}', exc_info=True)
        return jsonify({
            'error': 'Error interno',
            'message': 'Hubo un error procesando su solicitud'
        }), 500
