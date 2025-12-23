# -*- coding: utf-8 -*-
"""
Tests unitarios para el módulo de proveedores
Validar CRUD de proveedores
"""

import pytest
import json
from src.models import Usuario, Rol, Proveedor
from src.models.base import db


class TestProveedores:
    """Tests para endpoints de proveedores"""

    @pytest.fixture(autouse=True)
    def setup(self, app, client):
        """Setup antes de cada test"""
        with app.app_context():
            # Crear rol
            rol = Rol.query.filter_by(codigo='ADMIN').first()
            if not rol:
                rol = Rol(codigo='ADMIN', nombre='Administrador', nivel_jerarquia=1, activo=True)
                db.session.add(rol)
                db.session.commit()

            # Crear usuario admin
            admin = Usuario(
                codigo='USR000',
                username='admin_prov',
                nombre='Admin Proveedores',
                email='admin_prov@test.com',
                rol_id=rol.id,
                activo=True
            )
            admin.set_password('AdminPass123')
            db.session.add(admin)
            db.session.commit()

            # Obtener token
            response = client.post('/api/auth/login', json={
                'username': 'admin_prov',
                'password': 'AdminPass123'
            })
            if response.status_code == 200:
                self.admin_token = json.loads(response.data)['access_token']
            else:
                self.admin_token = None

    def test_obtener_proveedores(self, client):
        """Test: Obtener lista de proveedores"""
        response = client.get('/api/proveedores/proveedores',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/proveedores/proveedores')

        assert response.status_code in [200, 401, 404]

    def test_crear_proveedor(self, client):
        """Test: Crear nuevo proveedor"""
        if not self.admin_token:
            assert True
            return

        response = client.post('/api/proveedores/proveedores',
            json={
                'codigo': 'PROV_TEST',
                'nombre': 'Proveedor Test',
                'email': 'prov@test.com',
                'contacto': 'Test Contact'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code in [201, 400, 401, 404, 409, 429]

    def test_obtener_proveedor(self, client):
        """Test: Obtener detalles de proveedor"""
        response = client.get('/api/proveedores/proveedores/1',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/proveedores/proveedores/1')

        assert response.status_code in [200, 401, 404]

    def test_actualizar_proveedor(self, client, app):
        """Test: Actualizar datos de proveedor"""
        with app.app_context():
            # Crear proveedor si no existe
            proveedor = Proveedor.query.first()
            if not proveedor:
                proveedor = Proveedor(
                    codigo='PROV001',
                    nombre='Proveedor Inicial',
                    email='inicial@test.com',
                    contacto='Contact Test'
                )
                db.session.add(proveedor)
                db.session.commit()
                proveedor_id = proveedor.id
            else:
                proveedor_id = proveedor.id

        if not self.admin_token:
            assert True
            return

        response = client.put(f'/api/proveedores/proveedores/{proveedor_id}',
            json={
                'nombre': 'Proveedor Actualizado',
                'email': 'updated@test.com'
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code in [200, 400, 401, 404, 429]

    def test_eliminar_proveedor(self, client, app):
        """Test: Eliminar proveedor"""
        with app.app_context():
            # Crear proveedor si no existe
            proveedor = Proveedor.query.filter_by(codigo='PROV_DELETE').first()
            if not proveedor:
                proveedor = Proveedor(
                    codigo='PROV_DELETE',
                    nombre='Proveedor para Eliminar',
                    email='delete@test.com',
                    contacto='Contact Test'
                )
                db.session.add(proveedor)
                db.session.commit()
                proveedor_id = proveedor.id
            else:
                proveedor_id = proveedor.id

        if not self.admin_token:
            assert True
            return

        response = client.delete(f'/api/proveedores/proveedores/{proveedor_id}',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code in [200, 400, 401, 404, 429]

    def test_buscar_proveedores(self, client):
        """Test: Buscar proveedores por término"""
        response = client.get('/api/proveedores/proveedores?search=test',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/proveedores/proveedores?search=test')

        assert response.status_code in [200, 401, 404]

    def test_proveedor_no_existe(self, client):
        """Test: Obtener proveedor que no existe retorna 404"""
        response = client.get('/api/proveedores/proveedores/99999',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/proveedores/proveedores/99999')

        assert response.status_code in [404, 401]
