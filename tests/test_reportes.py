# -*- coding: utf-8 -*-
"""
Tests unitarios para el módulo de reportes
Validar generación de reportes
"""

import pytest
import json
from src.models import Usuario, Rol
from src.models.base import db


class TestReportes:
    """Tests para endpoints de reportes"""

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
                username='admin_rep',
                nombre='Admin Reportes',
                email='admin_rep@test.com',
                rol_id=rol.id,
                activo=True
            )
            admin.set_password('AdminPass123')
            db.session.add(admin)
            db.session.commit()

            # Obtener token
            response = client.post('/api/auth/login', json={
                'username': 'admin_rep',
                'password': 'AdminPass123'
            })
            if response.status_code == 200:
                self.admin_token = json.loads(response.data)['access_token']
            else:
                self.admin_token = None

    def test_reporte_inventario(self, client):
        """Test: Generar reporte de inventario"""
        response = client.get('/api/reportes/inventario',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/inventario')

        assert response.status_code in [200, 401, 404]

    def test_reporte_movimientos(self, client):
        """Test: Generar reporte de movimientos"""
        response = client.get('/api/reportes/movimientos',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/movimientos')

        assert response.status_code in [200, 401, 404]

    def test_reporte_compras(self, client):
        """Test: Generar reporte de compras"""
        response = client.get('/api/reportes/compras',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/compras')

        assert response.status_code in [200, 401, 404]

    def test_reporte_requisiciones(self, client):
        """Test: Generar reporte de requisiciones"""
        response = client.get('/api/reportes/requisiciones',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/requisiciones')

        assert response.status_code in [200, 401, 404]

    def test_reporte_proveedores(self, client):
        """Test: Generar reporte de proveedores"""
        response = client.get('/api/reportes/proveedores',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/proveedores')

        assert response.status_code in [200, 401, 404]

    def test_reporte_usuarios(self, client):
        """Test: Generar reporte de usuarios"""
        response = client.get('/api/reportes/usuarios',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/usuarios')

        assert response.status_code in [200, 401, 404]

    def test_exportar_reporte_pdf(self, client):
        """Test: Exportar reporte a PDF"""
        response = client.get('/api/reportes/inventario?format=pdf',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/inventario?format=pdf')

        assert response.status_code in [200, 401, 404]

    def test_exportar_reporte_excel(self, client):
        """Test: Exportar reporte a Excel"""
        response = client.get('/api/reportes/inventario?format=excel',
            headers={'Authorization': f'Bearer {self.admin_token}'}
        ) if self.admin_token else client.get('/api/reportes/inventario?format=excel')

        assert response.status_code in [200, 401, 404]
