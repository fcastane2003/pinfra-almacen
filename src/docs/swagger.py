"""Configuración simplificada de Swagger/OpenAPI sin dependencias externas"""
from flask import Blueprint, jsonify


def create_api(app):
    """
    Crear documentación Swagger/OpenAPI manualmente sin flask-restx
    Genera /api/swagger.json y /api/docs
    """
    # Crear blueprint para documentación
    docs_bp = Blueprint('docs', __name__, url_prefix='/api')
    
    @docs_bp.route('/swagger.json', methods=['GET'])
    def swagger_spec():
        """Endpoint que retorna la especificación Swagger en JSON"""
        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "Almacén PINFRA API",
                "version": "2.0.0",
                "description": "API RESTful para el sistema de gestión de almacén PINFRA",
                "contact": {
                    "name": "Soporte PINFRA",
                    "email": "soporte@pinfra.com"
                }
            },
            "servers": [
                {"url": "http://localhost:5000/api", "description": "Development"}
            ],
            "components": {
                "securitySchemes": {
                    "BearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    }
                }
            },
            "security": [{"BearerAuth": []}],
            "paths": {
                "/auth/login": {"post": {"summary": "Iniciar sesión", "tags": ["Auth"]}},
                "/auth/logout": {"post": {"summary": "Cerrar sesión", "tags": ["Auth"], "security": [{"BearerAuth": []}]}},
                "/usuarios": {"get": {"summary": "Listar usuarios", "tags": ["Usuarios"], "security": [{"BearerAuth": []}]}},
                "/inventario/productos": {"get": {"summary": "Listar productos", "tags": ["Inventario"], "security": [{"BearerAuth": []}]}},
                "/compras/ordenes": {"get": {"summary": "Listar órdenes", "tags": ["Compras"], "security": [{"BearerAuth": []}]}},
                "/requisiciones": {"get": {"summary": "Listar requisiciones", "tags": ["Requisiciones"], "security": [{"BearerAuth": []}]}},
                "/reportes/dashboard": {"get": {"summary": "Dashboard", "tags": ["Reportes"], "security": [{"BearerAuth": []}]}},
                "/proveedores": {"get": {"summary": "Listar proveedores", "tags": ["Proveedores"], "security": [{"BearerAuth": []}]}}
            }
        }
        return jsonify(spec)
    
    @docs_bp.route('/docs', methods=['GET'])
    def swagger_ui():
        """Página HTML para visualizar la documentación Swagger"""
        return """<!DOCTYPE html>
<html>
<head>
    <title>Almacén PINFRA API - Swagger UI</title>
    <meta charset="utf-8"/>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/swagger-ui/4.15.5/swagger-ui.min.css">
    <style>
        html { box-sizing: border-box; overflow-y: scroll; }
        *, *:before, *:after { box-sizing: inherit; }
        body { margin:0; padding: 0; background: #fafafa; }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/swagger-ui/4.15.5/swagger-ui.min.js"></script>
    <script>
        SwaggerUIBundle({
            url: "/api/swagger.json",
            dom_id: '#swagger-ui',
            presets: [
                SwaggerUIBundle.presets.apis,
                SwaggerUIBundle.SwaggerUIStandalonePreset
            ],
            layout: "BaseLayout"
        })
    </script>
</body>
</html>"""
    
    app.register_blueprint(docs_bp)
    return docs_bp


# Backward compatibility
SWAGGER_CONFIG = {
    'title': 'Almacén PINFRA API',
    'version': '2.0.0'
}

AUTHORIZATIONS = {
    'Bearer Auth': {'type': 'http', 'scheme': 'bearer', 'bearerFormat': 'JWT'}
}

ENDPOINT_DOCS = {
    'auth': {'count': 4},
    'usuarios': {'count': 5},
    'inventario': {'count': 6},
    'compras': {'count': 5},
    'requisiciones': {'count': 7},
    'reportes': {'count': 8},
    'proveedores': {'count': 6}
}
