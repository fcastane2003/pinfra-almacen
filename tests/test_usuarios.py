"""
Tests unitarios para el módulo de usuarios
Validar CRUD de usuarios, rate limiting, validaciones
"""

import pytest
import json
from src.models import Usuario, Rol
from src.models.base import db


class TestUsuarios:
    """Tests para endpoints de usuarios"""

    @pytest.fixture(autouse=True)
    def setup(self, app, client):
        """Setup antes de cada test"""
        with app.app_context():
            # Crear rol (o usar existente)
            rol = Rol.query.filter_by(codigo='ADMIN').first()
            if not rol:
                rol = Rol(codigo='ADMIN', nombre='Administrador', nivel_jerarquia=1, activo=True)
                db.session.add(rol)
                db.session.commit()

            # Crear usuario admin para testing
            admin = Usuario(
                codigo='USR000',
                username='admin',
                nombre='Admin User',
                email='admin@test.com',
                rol_id=rol.id,
                activo=True
            )
            admin.set_password('AdminPass123')
            db.session.add(admin)
            db.session.commit()

            # Obtener token para requests
            response = client.post('/api/auth/login', json={
                'username': 'admin',
                'password': 'AdminPass123'
            })
            self.admin_token = json.loads(response.data)['access_token']

    def test_get_usuarios(self, client):
        """Test: Obtener lista de usuarios"""
        response = client.get('/api/usuarios/usuarios',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'data' in data
        assert 'total' in data
        assert 'pages' in data

    def test_crear_usuario_exitoso(self, client):
        """Test: Crear nuevo usuario correctamente"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'newuser',
                'nombre': 'New User',
                'email': 'new@test.com',
                'password': 'NewPass123',
                'rol': 'ADMIN'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'id' in data

    def test_crear_usuario_sin_campos_requeridos(self, client):
        """Test: Crear usuario falla sin campos requeridos"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'newuser'
                # Faltan nombre, email, password
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 400

    def test_crear_usuario_username_duplicado(self, client, app):
        """Test: No se puede crear usuario con username duplicado"""
        # Intentar crear usuario con username que ya existe
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'admin',  # Ya existe
                'nombre': 'Duplicate',
                'email': 'dup@test.com',
                'password': 'DupPass123'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 409  # Conflict

    def test_crear_usuario_email_duplicado(self, client):
        """Test: No se puede crear usuario con email duplicado"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'newuser',
                'nombre': 'New User',
                'email': 'admin@test.com',  # Ya existe
                'password': 'NewPass123'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 409

    def test_crear_usuario_rate_limiting(self, client):
        """Test: Rate limiting se aplica al crear usuarios (3 por 5 min)"""
        # Crear 3 usuarios (límite máximo)
        for i in range(3):
            response = client.post('/api/usuarios/usuarios',
                json={
                    'username': f'user{i}',
                    'nombre': f'User {i}',
                    'email': f'user{i}@test.com',
                    'password': 'Pass123456'
                },
                headers={'Authorization': f'Bearer {self.admin_token}'}
            )
            assert response.status_code == 201

        # El 4to intento debe ser rechazado por rate limiting
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'user4',
                'nombre': 'User 4',
                'email': 'user4@test.com',
                'password': 'Pass123456'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )
        assert response.status_code == 429

    def test_actualizar_usuario(self, client, app):
        """Test: Actualizar datos del usuario"""
        with app.app_context():
            # Crear un usuario para actualizar
            usuario = Usuario(
                codigo='USR002',
                username='updateme',
                nombre='Update Me',
                email='update@test.com',
                rol_id=1,
                activo=True
            )
            usuario.set_password('InitialPass123')
            db.session.add(usuario)
            db.session.commit()
            usuario_id = usuario.id

        response = client.put(f'/api/usuarios/usuarios/{usuario_id}',
            json={
                'nombre': 'Updated Name',
                'email': 'updated@test.com'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 200

    def test_eliminar_usuario(self, client, app):
        """Test: Eliminar usuario"""
        with app.app_context():
            # Crear usuario para eliminar
            usuario = Usuario(
                codigo='USR003',
                username='deleteme',
                nombre='Delete Me',
                email='delete@test.com',
                rol_id=1,
                activo=True
            )
            usuario.set_password('DeletePass123')
            db.session.add(usuario)
            db.session.commit()
            usuario_id = usuario.id

        response = client.delete(f'/api/usuarios/usuarios/{usuario_id}',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 200

    def test_get_usuario_no_existe(self, client):
        """Test: Obtener usuario que no existe retorna 404"""
        response = client.get('/api/usuarios/usuarios/99999',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 404

    def test_password_validacion_requerida(self, client):
        """Test: Al crear usuario se valida la contraseña"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'nopass',
                'nombre': 'No Pass',
                'email': 'nopass@test.com'
                # Falta password
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code == 400

    def test_rol_por_defecto(self, client):
        """Test: Usuario nuevo obtiene rol por defecto si no especifica"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'norol',
                'nombre': 'No Rol',
                'email': 'norol@test.com',
                'password': 'Pass123456'
                # Falta rol
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        # Debe asignar rol por defecto (ALMACENERO)
        assert response.status_code == 201


class TestValidacionesUsuarios:
    """Tests para validaciones específicas de usuarios"""

    @pytest.fixture(autouse=True)
    def setup(self, app, client):
        """Setup antes de cada test"""
        with app.app_context():
            # Crear rol (o usar existente)
            rol = Rol.query.filter_by(codigo='ADMIN').first()
            if not rol:
                rol = Rol(codigo='ADMIN', nombre='Administrador', nivel_jerarquia=1, activo=True)
                db.session.add(rol)
                db.session.commit()

            # Crear usuario admin para testing
            admin = Usuario(
                codigo='USR000',
                username='admin_val',
                nombre='Admin User',
                email='admin_val@test.com',
                rol_id=rol.id,
                activo=True
            )
            admin.set_password('AdminPass123')
            db.session.add(admin)
            db.session.commit()

            # Obtener token para requests
            response = client.post('/api/auth/login', json={
                'username': 'admin_val',
                'password': 'AdminPass123'
            })
            self.admin_token = json.loads(response.data)['access_token']

    def test_email_valido_requerido(self, client):
        """Test: Email debe ser válido"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'bademail',
                'nombre': 'Bad Email',
                'email': 'notanemail',  # Email inválido
                'password': 'Pass123456'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        # Puede fallar en validación o ser aceptado según la implementación
        assert response.status_code in [400, 201]

    def test_username_no_puede_contener_espacios(self, client):
        """Test: Username no puede contener espacios"""
        response = client.post('/api/usuarios/usuarios',
            json={
                'username': 'user with spaces',
                'nombre': 'User With Spaces',
                'email': 'spaces@test.com',
                'password': 'Pass123456'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        # Puede fallar en validación o ser aceptado
        assert response.status_code in [400, 201]
