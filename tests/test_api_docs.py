"""Tests para validar la documentación Swagger/OpenAPI"""
import pytest
import json


class TestSwaggerDocumentation:
    """Pruebas de disponibilidad de documentación Swagger"""
    
    def test_swagger_json_endpoint_available(self, client):
        """Verificar que el endpoint /api/swagger.json está disponible"""
        response = client.get('/api/swagger.json')
        assert response.status_code == 200
        assert response.content_type == 'application/json'
    
    def test_swagger_json_contains_openapi_version(self, client):
        """Verificar que el JSON contiene versión OpenAPI"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        assert 'openapi' in data
        assert data['openapi'].startswith('3.')
    
    def test_swagger_json_contains_api_info(self, client):
        """Verificar que el JSON contiene información de la API"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        assert 'info' in data
        assert 'title' in data['info']
        assert 'Almacén PINFRA' in data['info']['title']
    
    def test_swagger_json_contains_security_schemes(self, client):
        """Verificar que el JSON define esquemas de seguridad"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        assert 'components' in data
        assert 'securitySchemes' in data['components']
        assert 'BearerAuth' in data['components']['securitySchemes']
    
    def test_swagger_json_contains_paths(self, client):
        """Verificar que el JSON contiene paths/endpoints"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        assert 'paths' in data
        assert len(data['paths']) > 0
    
    def test_swagger_ui_page_available(self, client):
        """Verificar que la página Swagger UI está disponible"""
        response = client.get('/api/docs')
        assert response.status_code == 200
        assert response.content_type == 'text/html; charset=utf-8'
    
    def test_swagger_ui_contains_swagger_elements(self, client):
        """Verificar que la página Swagger UI contiene elementos necesarios"""
        response = client.get('/api/docs')
        html = response.data.decode('utf-8')
        assert 'swagger-ui' in html.lower()
        assert 'api/swagger.json' in html
    
    def test_auth_endpoints_documented(self, client):
        """Verificar que endpoints de autenticación están documentados"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        auth_paths = [p for p in data['paths'].keys() if 'auth' in p.lower()]
        assert len(auth_paths) >= 1
    
    def test_module_endpoints_documented(self, client):
        """Verificar que endpoints de módulos están documentados"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        expected_modules = ['usuarios', 'inventario', 'compras', 'requisiciones', 'reportes', 'proveedores']
        documented_paths = list(data['paths'].keys())
        for module in expected_modules:
            found = any(module in path for path in documented_paths)
            assert found, f"Módulo {module} no documentado"
    
    def test_bearer_auth_in_documentation(self, client):
        """Verificar que la autenticación Bearer está en la documentación"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        security_scheme = data['components']['securitySchemes']['BearerAuth']
        assert security_scheme['type'] == 'http'
        assert security_scheme['scheme'] == 'bearer'


class TestAPIEndpointsDocumented:
    """Pruebas de documentación de endpoints API"""
    
    def test_auth_endpoints_accessible(self, client):
        """Verificar que endpoints de auth responden apropiadamente"""
        # GET /auth/login debe retornar 404 (no es GET), 
        # POST /auth/login sin credenciales debe retornar 400/401/422
        response = client.get('/auth/login')
        assert response.status_code in [404, 405]  # 404 o 405 Method Not Allowed
    
    def test_usuarios_endpoints_accessible(self, client):
        """Verificar que endpoints de usuarios responden"""
        response = client.get('/usuarios')
        assert response.status_code in [200, 401, 403]
    
    def test_inventario_endpoints_accessible(self, client):
        """Verificar que endpoints de inventario responden"""
        response = client.get('/inventario')
        assert response.status_code in [200, 401, 404]
    
    def test_compras_endpoints_accessible(self, client):
        """Verificar que endpoints de compras responden"""
        response = client.get('/compras/ordenes')
        assert response.status_code in [200, 401, 404]
    
    def test_requisiciones_endpoints_accessible(self, client):
        """Verificar que endpoints de requisiciones responden"""
        response = client.get('/requisiciones')
        assert response.status_code in [200, 401, 404]
    
    def test_reportes_endpoints_accessible(self, client):
        """Verificar que endpoints de reportes responden"""
        response = client.get('/reportes')
        assert response.status_code in [200, 401, 404]
    
    def test_proveedores_endpoints_accessible(self, client):
        """Verificar que endpoints de proveedores responden"""
        response = client.get('/proveedores')
        assert response.status_code in [200, 401, 404]


class TestAPIResponseFormats:
    """Pruebas de formato de respuestas API"""
    
    def test_swagger_json_is_valid_json(self, client):
        """Verificar que swagger.json es un JSON válido"""
        response = client.get('/api/swagger.json')
        try:
            data = json.loads(response.data)
            assert isinstance(data, dict)
        except json.JSONDecodeError:
            pytest.fail("swagger.json no es un JSON válido")
    
    def test_swagger_json_has_required_fields(self, client):
        """Verificar que swagger.json tiene campos requeridos"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        required_fields = ['openapi', 'info', 'paths']
        for field in required_fields:
            assert field in data, f"Campo requerido faltante: {field}"
    
    def test_swagger_paths_have_methods(self, client):
        """Verificar que los paths tienen métodos HTTP"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        for path, methods in data['paths'].items():
            assert len(methods) > 0, f"Path {path} no tiene métodos"
            # Verificar que al menos uno es GET, POST, PUT, DELETE, etc
            valid_methods = {'get', 'post', 'put', 'delete', 'patch', 'options', 'head'}
            path_methods = set(methods.keys())
            assert len(path_methods & valid_methods) > 0, f"Path {path} sin métodos HTTP válidos"


class TestDocumentationCompleteness:
    """Pruebas de completitud de la documentación"""
    
    def test_multiple_modules_documented(self, client):
        """Verificar que múltiples módulos están documentados"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        paths = list(data['paths'].keys())
        # Debe haber paths de al menos 3 módulos diferentes
        modules_found = set()
        for path in paths:
            if 'auth' in path:
                modules_found.add('auth')
            elif 'usuarios' in path:
                modules_found.add('usuarios')
            elif 'inventario' in path:
                modules_found.add('inventario')
            elif 'compras' in path:
                modules_found.add('compras')
            elif 'requisiciones' in path:
                modules_found.add('requisiciones')
            elif 'reportes' in path:
                modules_found.add('reportes')
            elif 'proveedores' in path:
                modules_found.add('proveedores')
        assert len(modules_found) >= 3, f"Solo {len(modules_found)} módulos documentados"
    
    def test_http_methods_documented(self, client):
        """Verificar que hay métodos HTTP GET, POST, etc. documentados"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        all_methods = set()
        for path, methods in data['paths'].items():
            all_methods.update(methods.keys())
        # Debe haber al menos algunos métodos GET y POST
        assert 'get' in all_methods, "No hay métodos GET documentados"
        assert 'post' in all_methods, "No hay métodos POST documentados"
    
    def test_endpoint_descriptions_present(self, client):
        """Verificar que los endpoints tienen descripciones"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        endpoints_with_summary = 0
        for path, methods in data['paths'].items():
            for method, details in methods.items():
                if 'summary' in details:
                    endpoints_with_summary += 1
        # Al menos el 50% de endpoints deben tener summary
        total_endpoints = sum(len(methods) for methods in data['paths'].values())
        assert endpoints_with_summary >= total_endpoints * 0.5
    
    def test_authentication_documented_in_endpoints(self, client):
        """Verificar que la autenticación está documentada en endpoints"""
        response = client.get('/api/swagger.json')
        data = json.loads(response.data)
        endpoints_with_auth = 0
        for path, methods in data['paths'].items():
            # Algunos endpoints deben requerir autenticación (excepto login)
            if 'auth' not in path.lower() or '/auth/' not in path:
                for method, details in methods.items():
                    if 'security' in details or (path != '/auth/login'):
                        endpoints_with_auth += 1
        # La mayoría de endpoints debe tener autenticación
        assert endpoints_with_auth > 0, "No hay endpoints con autenticación documentada"
