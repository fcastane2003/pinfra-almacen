# -*- coding: utf-8 -*-
"""
Tests unitarios para ProcesoCompraService (Fase 3).
"""

import pytest
from src.models import Usuario, Rol, Requisicion, SolicitudCompra
from src.models.base import db
from src.services.proceso_compra_service import ProcesoCompraService


class TestProcesoCompraService:
    @pytest.fixture(autouse=True)
    def setup(self, app):
        with app.app_context():
            rol = Rol.query.filter_by(codigo='ADMIN').first()
            if not rol:
                rol = Rol(codigo='ADMIN', nombre='Administrador', nivel_jerarquia=1, activo=True)
                db.session.add(rol)
                db.session.commit()

            usuario = Usuario.query.filter_by(username='svc_proceso').first()
            if not usuario:
                usuario = Usuario(
                    codigo='USR-SVC',
                    username='svc_proceso',
                    nombre='Usuario Servicio Proceso Compra',
                    email='svc_proceso@test.com',
                    rol_id=rol.id,
                    activo=True
                )
                usuario.set_password('AdminPass123')
                db.session.add(usuario)
                db.session.commit()

            self.usuario_id = usuario.id

    def test_iniciar_proceso_compra_crea_solicitud(self, app):
        with app.app_context():
            req = Requisicion(
                numero='REQ-TEST-001',
                solicitante_id=self.usuario_id,
                estado='Aprobada'
            )
            db.session.add(req)
            db.session.commit()

            solicitud = ProcesoCompraService.iniciar_proceso_compra(
                requisicion_id=req.id,
                usuario_id=self.usuario_id
            )

            assert solicitud is not None
            assert solicitud.requisicion_id == req.id
            assert solicitud.estado == 'BORRADOR'
            assert SolicitudCompra.query.filter_by(requisicion_id=req.id).count() == 1

    def test_iniciar_proceso_compra_falla_si_no_aprobada(self, app):
        with app.app_context():
            req = Requisicion(
                numero='REQ-TEST-002',
                solicitante_id=self.usuario_id,
                estado='Pendiente'
            )
            db.session.add(req)
            db.session.commit()

            with pytest.raises(ValueError, match='requisiciones aprobadas'):
                ProcesoCompraService.iniciar_proceso_compra(
                    requisicion_id=req.id,
                    usuario_id=self.usuario_id
                )
