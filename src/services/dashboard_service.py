"""
Servicio de dashboard para proceso de compra.
"""
from sqlalchemy import func
from src.models import db
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra, Factura
from src.models.proceso_compra import SolicitudCompra, PagoProveedor


class DashboardService:
    @staticmethod
    def get_resumen_proceso_compra() -> dict:
        total = SolicitudCompra.query.count()
        por_estado = db.session.query(
            SolicitudCompra.estado,
            func.count(SolicitudCompra.id)
        ).group_by(SolicitudCompra.estado).all()

        monto_total = db.session.query(func.sum(OrdenCompra.total)).join(
            SolicitudCompra, SolicitudCompra.orden_compra_id == OrdenCompra.id
        ).scalar() or 0

        return {
            'total': total,
            'por_estado': {estado: count for estado, count in por_estado},
            'monto_total': float(monto_total),
        }

    @staticmethod
    def get_linea_tiempo(requisicion_id: int) -> list:
        eventos = []

        req = Requisicion.query.get(requisicion_id)
        if req:
            eventos.append({
                'tipo': 'REQUISICION',
                'estado': req.estado,
                'fecha': req.fecha_solicitud.isoformat() if req.fecha_solicitud else None,
                'referencia_id': req.id,
                'descripcion': f"Requisición {req.numero}"
            })

        solicitudes = SolicitudCompra.query.filter_by(requisicion_id=requisicion_id).all()
        for s in solicitudes:
            eventos.append({
                'tipo': 'SOLICITUD_COMPRA',
                'estado': s.estado,
                'fecha': s.actualizado_en.isoformat() if s.actualizado_en else None,
                'referencia_id': s.id,
                'descripcion': f"Solicitud de compra {s.id}"
            })

            if s.orden_compra_id:
                orden = OrdenCompra.query.get(s.orden_compra_id)
                if orden:
                    eventos.append({
                        'tipo': 'ORDEN_COMPRA',
                        'estado': orden.estado,
                        'fecha': orden.fecha_creacion.isoformat() if orden.fecha_creacion else None,
                        'referencia_id': orden.id,
                        'descripcion': f"OC {orden.numero}"
                    })

                    facturas = Factura.query.filter_by(orden_compra_id=orden.id).all()
                    for f in facturas:
                        eventos.append({
                            'tipo': 'FACTURA',
                            'estado': f.estado,
                            'fecha': f.fecha_recepcion.isoformat() if f.fecha_recepcion else None,
                            'referencia_id': f.id,
                            'descripcion': f"Factura {f.numero_factura}"
                        })

                        pagos = PagoProveedor.query.filter_by(factura_id=f.id).all()
                        for p in pagos:
                            eventos.append({
                                'tipo': 'PAGO',
                                'estado': p.estado,
                                'fecha': p.fecha_pago.isoformat() if p.fecha_pago else None,
                                'referencia_id': p.id,
                                'descripcion': f"Pago por {float(p.monto_pagado):.2f}"
                            })

        return sorted(eventos, key=lambda e: e['fecha'] or '')

    @staticmethod
    def get_metricas_clave() -> dict:
        return {
            'requisiciones_activas': Requisicion.query.filter(
                Requisicion.estado.in_(['Pendiente', 'Validada', 'Aprobada'])
            ).count(),
            'solicitudes_activas': SolicitudCompra.query.filter(
                ~SolicitudCompra.estado.in_(['RECHAZADA', 'CERRADA'])
            ).count(),
            'cotizaciones_pendientes': SolicitudCompra.query.filter_by(estado='COTIZANDO').count(),
            'facturas_por_pagar': Factura.query.filter(
                Factura.estado == 'Completada',
                ~Factura.id.in_(db.session.query(PagoProveedor.factura_id).distinct())
            ).count(),
            'pagos_registrados': PagoProveedor.query.count()
        }
