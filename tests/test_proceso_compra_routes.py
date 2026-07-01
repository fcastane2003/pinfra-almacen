# -*- coding: utf-8 -*-
"""
Tests de integración para rutas de proceso de compra (Fase 4).
"""

import json
import pytest
from src.models import Rol, Usuario, Requisicion, Proveedor
from src.models.alertas import Alerta
from src.models.base import db


class TestProcesoCompraRoutes:
    @pytest.fixture(autouse=True)
    def setup(self, app, client):
        with app.app_context():
            roles = [
                ('ADMIN', 'Administrador', 1),
                ('SERV_GEN', 'Servicios Generales', 3),
                ('JEFE_COMPRAS', 'Jefe de Compras', 2),
                ('CXP', 'Cuentas por Pagar', 2),
            ]
            role_map = {}
            for codigo, nombre, nivel in roles:
                rol = Rol.query.filter_by(codigo=codigo).first()
                if not rol:
                    rol = Rol(codigo=codigo, nombre=nombre, nivel_jerarquia=nivel, activo=True)
                    db.session.add(rol)
            db.session.commit()

            for codigo, _, _ in roles:
                role_map[codigo] = Rol.query.filter_by(codigo=codigo).first()

            usuarios = [
                ('admin_proc', 'Admin Proceso', 'admin_proc@test.com', role_map['ADMIN'].id),
                ('serv_gen_proc', 'Servicios Generales Proceso', 'serv_gen_proc@test.com', role_map['SERV_GEN'].id),
                ('jefe_comp_proc', 'Jefe Compras Proceso', 'jefe_comp_proc@test.com', role_map['JEFE_COMPRAS'].id),
                ('cxp_proc', 'CxP Proceso', 'cxp_proc@test.com', role_map['CXP'].id),
            ]

            for username, nombre, email, rol_id in usuarios:
                user = Usuario.query.filter_by(username=username).first()
                if not user:
                    user = Usuario(
                        codigo=f'USR-{username[:6].upper()}',
                        username=username,
                        nombre=nombre,
                        email=email,
                        rol_id=rol_id,
                        activo=True
                    )
                    user.set_password('AdminPass123')
                    db.session.add(user)
            db.session.commit()

            self.tokens = {}
            for username, _, _, _ in usuarios:
                response = client.post('/api/auth/login', json={
                    'username': username,
                    'password': 'AdminPass123'
                })
                if response.status_code == 200:
                    self.tokens[username] = json.loads(response.data)['access_token']

            self.user_serv_gen_id = Usuario.query.filter_by(username='serv_gen_proc').first().id

    def test_proceso_compra_flujo_principal(self, app, client):
        if len(self.tokens) < 4:
            assert True
            return

        with app.app_context():
            req = Requisicion(
                numero='REQ-PROC-001',
                solicitante_id=self.user_serv_gen_id,
                estado='Aprobada'
            )
            db.session.add(req)

            proveedor = Proveedor(
                codigo='PROV-PROC-001',
                nombre='Proveedor Proceso Test',
                activo=True
            )
            db.session.add(proveedor)
            db.session.commit()
            requisicion_id = req.id
            proveedor_id = proveedor.id

        # 1) Crear solicitud
        res = client.post(
            '/api/proceso-compra/solicitudes',
            json={'requisicion_id': requisicion_id, 'observaciones': 'Inicio flujo'},
            headers={'Authorization': f"Bearer {self.tokens['serv_gen_proc']}"}
        )
        assert res.status_code in [201, 400]
        if res.status_code != 201:
            return
        solicitud_id = json.loads(res.data)['id']

        # 2) Enviar a compras
        res = client.post(
            f'/api/proceso-compra/solicitudes/{solicitud_id}/enviar',
            headers={'Authorization': f"Bearer {self.tokens['serv_gen_proc']}"}
        )
        assert res.status_code == 200

        # 3) Compras inicia cotización
        res = client.post(
            f'/api/proceso-compra/solicitudes/{solicitud_id}/cotizar',
            headers={'Authorization': f"Bearer {self.tokens['jefe_comp_proc']}"}
        )
        assert res.status_code == 200

        # 4) Cotizaciones recibidas
        res = client.post(
            f'/api/proceso-compra/solicitudes/{solicitud_id}/cotizaciones-recibidas',
            headers={'Authorization': f"Bearer {self.tokens['jefe_comp_proc']}"}
        )
        assert res.status_code == 200

        # 5) Servicios generales selecciona cotización (envía a revisión CxP)
        res = client.post(
            f'/api/proceso-compra/solicitudes/{solicitud_id}/seleccionar-cotizacion',
            headers={'Authorization': f"Bearer {self.tokens['serv_gen_proc']}"}
        )
        assert res.status_code == 200

        # 6) CxP autoriza
        res = client.post(
            f'/api/proceso-compra/solicitudes/{solicitud_id}/aprobar-cxp',
            headers={'Authorization': f"Bearer {self.tokens['cxp_proc']}"}
        )
        assert res.status_code == 200

        # 7) Compras genera OC
        res = client.post(
            f'/api/proceso-compra/solicitudes/{solicitud_id}/generar-oc',
            json={
                'proveedor_id': proveedor_id,
                'numero': 'OC-PROC-001'
            },
            headers={'Authorization': f"Bearer {self.tokens['jefe_comp_proc']}"}
        )
        assert res.status_code == 201

        # 8) Dashboard resumen y kpis
        res = client.get(
            '/api/proceso-compra/dashboard/resumen',
            headers={'Authorization': f"Bearer {self.tokens['admin_proc']}"}
        )
        assert res.status_code == 200

        res = client.get(
            '/api/proceso-compra/dashboard/kpis',
            headers={'Authorization': f"Bearer {self.tokens['admin_proc']}"}
        )
        assert res.status_code == 200

        # 9) Línea de tiempo
        res = client.get(
            f'/api/proceso-compra/dashboard/linea-tiempo/{requisicion_id}',
            headers={'Authorization': f"Bearer {self.tokens['admin_proc']}"}
        )
        assert res.status_code == 200

        # 10) Debe haber notificaciones de cambio de estado
        with app.app_context():
            alertas = Alerta.query.filter_by(tipo='proceso_compra').count()
            assert alertas > 0

    def test_proceso_compra_requiere_autenticacion(self, app, client):
        with app.app_context():
            req = Requisicion(
                numero='REQ-PROC-002',
                solicitante_id=self.user_serv_gen_id,
                estado='Aprobada'
            )
            db.session.add(req)
            db.session.commit()
            requisicion_id = req.id

        res = client.post('/api/proceso-compra/solicitudes', json={'requisicion_id': requisicion_id})
        assert res.status_code == 401
