"""
Sistema básico de notificaciones para proceso de compra.
"""
from datetime import datetime
from src.models import db
from src.models.alertas import Alerta
from src.services.audit_service import SystemLogger


class SistemaNotificaciones:
    @staticmethod
    def _crear_alerta(titulo: str, descripcion: str, prioridad: str = 'media', usuario_id: int = None):
        alerta = Alerta(
            tipo='proceso_compra',
            titulo=titulo,
            descripcion=descripcion,
            prioridad=prioridad,
            estado='activa',
            usuario_id=usuario_id,
            datos_adicionales={'origen': 'proceso_compra', 'fecha': datetime.utcnow().isoformat()}
        )
        db.session.add(alerta)
        db.session.commit()
        return alerta

    @staticmethod
    def notificar_cambio_estado(solicitud_id: int, estado_anterior: str, estado_nuevo: str, usuario_destino: int = None):
        titulo = f"Cambio de estado solicitud #{solicitud_id}"
        descripcion = f"La solicitud cambió de {estado_anterior} a {estado_nuevo}"
        alerta = SistemaNotificaciones._crear_alerta(
            titulo=titulo,
            descripcion=descripcion,
            prioridad='alta' if estado_nuevo in ['EN_REVISION_CXP', 'AUTORIZADA', 'RECHAZADA'] else 'media',
            usuario_id=usuario_destino
        )
        SystemLogger.log_action(
            accion='NOTIFICACION_ESTADO',
            tabla='solicitudes_compra',
            descripcion=descripcion,
            detalles={'solicitud_id': solicitud_id, 'estado_anterior': estado_anterior, 'estado_nuevo': estado_nuevo},
            registro_id=solicitud_id
        )
        return alerta

    @staticmethod
    def notificar_compra_aprobada(solicitud_id: int, usuario_destino: int = None):
        return SistemaNotificaciones._crear_alerta(
            titulo=f"Compra autorizada #{solicitud_id}",
            descripcion="La solicitud fue autorizada por CxP y está lista para generar OC.",
            prioridad='alta',
            usuario_id=usuario_destino
        )

    @staticmethod
    def notificar_pago_registrado(solicitud_id: int, usuario_destino: int = None):
        return SistemaNotificaciones._crear_alerta(
            titulo=f"Pago registrado solicitud #{solicitud_id}",
            descripcion="Se registró el pago y el proceso continúa con proveedor.",
            prioridad='media',
            usuario_id=usuario_destino
        )
