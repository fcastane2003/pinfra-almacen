"""
Suite de tests unitarios básicos para el sistema
Ejecutar con: pytest tests/ -v --cov=src/ --cov-report=html
"""
import pytest
from flask import Flask
from src.models import db, Usuario, Producto, Requisicion
import json


@pytest.fixture
def app():
    """Crear aplicación de prueba"""
    app = Flask(__name__)
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['JWT_SECRET_KEY'] = 'test-secret-key'
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Cliente de prueba"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI runner"""
    return app.test_cli_runner()


class TestAuth:
    """Tests para autenticación"""
    
    def test_login_exitoso(self, client, app):
        """Test login con credenciales válidas"""
        with app.app_context():
            # Crear usuario de prueba
            usuario = Usuario(
                nombre_usuario='testuser',
                email='test@example.com',
                rol_id=1
            )
            usuario.establecer_password('password123')
            db.session.add(usuario)
            db.session.commit()
            
            # Intentar login
            response = client.post('/api/auth/login', json={
                'nombre_usuario': 'testuser',
                'password': 'password123'
            })
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] == True
            assert 'token' in data['data']
    
    def test_login_contraseña_incorrecta(self, client, app):
        """Test login con contraseña incorrecta"""
        with app.app_context():
            usuario = Usuario(
                nombre_usuario='testuser',
                email='test@example.com',
                rol_id=1
            )
            usuario.establecer_password('password123')
            db.session.add(usuario)
            db.session.commit()
            
            response = client.post('/api/auth/login', json={
                'nombre_usuario': 'testuser',
                'password': 'wrongpassword'
            })
            
            assert response.status_code == 401
            data = json.loads(response.data)
            assert data['success'] == False
    
    def test_login_usuario_no_existe(self, client):
        """Test login usuario que no existe"""
        response = client.post('/api/auth/login', json={
            'nombre_usuario': 'noexiste',
            'password': 'password123'
        })
        
        assert response.status_code == 401


class TestProductos:
    """Tests para productos"""
    
    def test_listar_productos(self, client, app):
        """Test listar productos"""
        with app.app_context():
            # Crear producto de prueba
            producto = Producto(
                sku='TEST001',
                nombre='Producto Test',
                costo_unitario=100.00,
                stock_actual=10
            )
            db.session.add(producto)
            db.session.commit()
        
        response = client.get('/api/inventario/productos?page=1&per_page=10')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'data' in data
    
    def test_crear_producto(self, client, app):
        """Test crear nuevo producto"""
        response = client.post('/api/inventario/productos', json={
            'sku': 'TEST002',
            'nombre': 'Nuevo Producto',
            'costo_unitario': 50.00,
            'stock_actual': 5
        })
        
        assert response.status_code in [200, 201]
        data = json.loads(response.data)
        assert 'data' in data or 'success' in data
    
    def test_actualizar_producto(self, client, app):
        """Test actualizar producto"""
        with app.app_context():
            producto = Producto(
                sku='TEST003',
                nombre='Producto Update',
                costo_unitario=100.00,
                stock_actual=10
            )
            db.session.add(producto)
            db.session.commit()
            producto_id = producto.id
        
        response = client.put(f'/api/inventario/productos/{producto_id}', json={
            'nombre': 'Producto Actualizado',
            'stock_actual': 20
        })
        
        assert response.status_code in [200, 204]


class TestRequisiciones:
    """Tests para requisiciones"""
    
    def test_listar_requisiciones(self, client):
        """Test listar requisiciones"""
        response = client.get('/api/requisiciones/requisiciones?page=1&per_page=10')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'data' in data or 'requisiciones' in data
    
    def test_crear_requisicion(self, client):
        """Test crear requisición"""
        response = client.post('/api/requisiciones/requisiciones', json={
            'descripcion': 'Requisición de prueba',
            'prioridad': 'NORMAL',
            'detalles': []
        })
        
        # Puede ser 200, 201 o 422 dependiendo de validación
        assert response.status_code in [200, 201, 422]


class TestReportes:
    """Tests para reportes"""
    
    def test_resumen_reportes(self, client):
        """Test endpoint de resumen"""
        response = client.get('/api/reportes/resumen')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'data' in data or 'success' in data
    
    def test_movimientos_reportes(self, client):
        """Test endpoint de movimientos"""
        response = client.get('/api/reportes/movimientos?page=1&per_page=10')
        assert response.status_code == 200


class TestConfiguracion:
    """Tests para configuración y mantenimiento"""
    
    def test_info_sistema(self, client):
        """Test endpoint de información del sistema"""
        response = client.get('/api/configuracion/info-sistema')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'data' in data or 'version' in data
    
    def test_logs(self, client):
        """Test endpoint de logs"""
        response = client.get('/api/configuracion/logs')
        assert response.status_code == 200


class TestErrorHandling:
    """Tests para manejo de errores"""
    
    def test_endpoint_no_existe(self, client):
        """Test acceder endpoint que no existe"""
        response = client.get('/api/noexiste')
        assert response.status_code == 404
    
    def test_metodo_no_permitido(self, client):
        """Test usar método HTTP no permitido"""
        response = client.delete('/api/auth/login')
        assert response.status_code in [404, 405]


class TestValidacion:
    """Tests para validación"""
    
    def test_producto_sin_campos_requeridos(self, client):
        """Test crear producto sin campos requeridos"""
        response = client.post('/api/inventario/productos', json={
            'nombre': 'Sin SKU'  # Falta SKU y costo
        })
        
        # Debe retornar error 400 o 422
        assert response.status_code in [400, 422]
    
    def test_costo_negativo(self, client):
        """Test crear producto con costo negativo"""
        response = client.post('/api/inventario/productos', json={
            'sku': 'NEGATIVO',
            'nombre': 'Producto',
            'costo_unitario': -100  # Inválido
        })
        
        assert response.status_code in [400, 422]


# ==================== HELPER FUNCTIONS ====================

def create_test_usuario(app, nombre='testuser', rol_id=1):
    """Helper para crear usuario de prueba"""
    with app.app_context():
        usuario = Usuario(
            nombre_usuario=nombre,
            email=f'{nombre}@example.com',
            rol_id=rol_id
        )
        usuario.establecer_password('testpass123')
        db.session.add(usuario)
        db.session.commit()
        return usuario


def create_test_producto(app, sku='TEST', nombre='Test Producto'):
    """Helper para crear producto de prueba"""
    with app.app_context():
        producto = Producto(
            sku=sku,
            nombre=nombre,
            costo_unitario=100.00,
            stock_actual=10
        )
        db.session.add(producto)
        db.session.commit()
        return producto


def get_auth_headers(client, app, username='testuser', password='testpass123'):
    """Helper para obtener headers de autenticación"""
    with app.app_context():
        # Crear usuario
        usuario = Usuario(
            nombre_usuario=username,
            email=f'{username}@example.com',
            rol_id=1
        )
        usuario.establecer_password(password)
        db.session.add(usuario)
        db.session.commit()
    
    # Login
    response = client.post('/api/auth/login', json={
        'nombre_usuario': username,
        'password': password
    })
    
    if response.status_code == 200:
        data = json.loads(response.data)
        token = data.get('data', {}).get('token')
        return {'Authorization': f'Bearer {token}'}
    
    return {}
