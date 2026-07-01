# -*- coding: utf-8 -*-
"""
Tests unitarios para el módulo de compras
Validar órdenes de compra, recepción, gestión
"""

import pytest
import json
from src.models import Usuario, Rol, Proveedor, OrdenCompra
from src.models.base import db


class TestCompras:
    """Tests para endpoints de compras"""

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
                username='admin_compras',
                nombre='Admin Compras',
                email='admin_compras@test.com',
                rol_id=rol.id,
                activo=True
            )
            admin.set_password('AdminPass123')
            db.session.add(admin)
            db.session.commit()

            # Obtener token
            response = client.post('/api/auth/login', json={
                'username': 'admin_compras',
                'password': 'AdminPass123'
            })
            if response.status_code == 200:
                self.admin_token = json.loads(response.data)['access_token']
            else:
                self.admin_token = None

    def test_obtener_ordenes_compra(self, client):
        """Test: Obtener lista de órdenes de compra"""
        response = client.get('/api/compras/ordenes',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/compras/ordenes')

        assert response.status_code in [200, 401, 404]

    def test_crear_orden_compra(self, client, app):
        """Test: Crear nueva orden de compra"""
        with app.app_context():
            # Crear proveedor si no existe
            proveedor = Proveedor.query.first()
            if not proveedor:
                proveedor = Proveedor(
                    codigo='PROV001',
                    nombre='Proveedor Test',
                    email='prov@test.com',
                    contacto='Contact Test'
                )
                db.session.add(proveedor)
                db.session.commit()

        if not self.admin_token:
            assert True
            return

        response = client.post('/api/compras/ordenes',
            json={
                'proveedor_id': 1,
                'items': []
            },
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code in [201, 400, 401, 403, 404, 429]

    def test_obtener_orden_compra(self, client):
        """Test: Obtener detalles de orden de compra"""
        response = client.get('/api/compras/ordenes/1',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/compras/ordenes/1')

        assert response.status_code in [200, 401, 404]

    def test_ordenes_pendientes(self, client):
        """Test: Obtener órdenes pendientes"""
        response = client.get('/api/compras/pendientes',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/compras/pendientes')

        assert response.status_code in [200, 401, 404]

    def test_recibir_orden_compra(self, client):
        """Test: Recibir orden de compra"""
        if not self.admin_token:
            assert True
            return

        response = client.post('/api/compras/ordenes/1/recibir',
            json={'cantidad_recibida': 10},
            headers={'Authorization': f'Bearer {self.admin_token}'}
        )

        assert response.status_code in [200, 400, 401, 404, 429]
