"""
Servicio de proceso de compra.
Centraliza transiciones de estado y trazabilidad entre requisición, OC y pago.
"""
from datetime import datetime
from src.models import db
from src.models.compras import Factura, OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion
from src.models.proceso_compra import SolicitudCompra, PagoProveedor


class ProcesoCompraService:
    ESTADOS_FINALES = {'RECHAZADA', 'CERRADA'}
    TRANSICIONES_PERMITIDAS = {
        'BORRADOR': {'ENVIADA'},
        'ENVIADA': {'COTIZANDO', 'RECHAZADA'},
        'COTIZANDO': {'COTIZACIONES_RECIBIDAS', 'RECHAZADA'},
        'COTIZACIONES_RECIBIDAS': {'COTIZACION_SELECCIONADA', 'RECHAZADA'},
        'COTIZACION_SELECCIONADA': {'EN_REVISION_CXP', 'RECHAZADA'},
        'EN_REVISION_CXP': {'AUTORIZADA', 'RECHAZADA'},
        'AUTORIZADA': {'OC_GENERADA', 'RECHAZADA'},
        'OC_GENERADA': {'FACTURA_RECIBIDA', 'RECHAZADA'},
        'FACTURA_RECIBIDA': {'PAGADA', 'RECHAZADA'},
        'PAGADA': {'EN_PREPARACION', 'RECHAZADA'},
        'EN_PREPARACION': {'EN_TRANSITO', 'RECHAZADA'},
        'EN_TRANSITO': {'RECIBIDA', 'RECHAZADA'},
        'RECIBIDA': {'CERRADA', 'RECHAZADA'},
    }

    @staticmethod
    def _validar_transicion(estado_actual: str, estado_nuevo: str) -> None:
        permitidos = ProcesoCompraService.TRANSICIONES_PERMITIDAS.get(estado_actual, set())
        if estado_nuevo not in permitidos:
            raise ValueError(
                f"Transición inválida: {estado_actual} -> {estado_nuevo}. "
                f"Permitidas: {sorted(list(permitidos))}"
            )

    @staticmethod
    def iniciar_proceso_compra(requisicion_id: int, usuario_id: int, observaciones: str = None, auto_commit: bool = True) -> SolicitudCompra:
        requisicion = Requisicion.query.get(requisicion_id)
        if not requisicion:
            raise ValueError("Requisición no encontrada")

        if requisicion.estado != 'Aprobada':
            raise ValueError("Solo se puede iniciar proceso de compra para requisiciones aprobadas")

        solicitud_activa = SolicitudCompra.query.filter(
            SolicitudCompra.requisicion_id == requisicion_id,
            ~SolicitudCompra.estado.in_(ProcesoCompraService.ESTADOS_FINALES)
        ).first()
        if solicitud_activa:
            return solicitud_activa

        solicitud = SolicitudCompra(
            requisicion_id=requisicion_id,
            estado='BORRADOR',
            observaciones=observaciones,
            creado_por_id=usuario_id,
            actualizado_por_id=usuario_id
        )
        db.session.add(solicitud)

        if auto_commit:
            db.session.commit()
        return solicitud

    @staticmethod
    def cambiar_estado(solicitud_id: int, estado_nuevo: str, usuario_id: int, observaciones: str = None, auto_commit: bool = True) -> SolicitudCompra:
        solicitud = SolicitudCompra.query.get(solicitud_id)
        if not solicitud:
            raise ValueError("Solicitud de compra no encontrada")

        ProcesoCompraService._validar_transicion(solicitud.estado, estado_nuevo)
        solicitud.estado = estado_nuevo
        solicitud.actualizado_por_id = usuario_id

        if observaciones:
            solicitud.observaciones = observaciones

        if estado_nuevo == 'ENVIADA':
            solicitud.fecha_envio_compras = datetime.utcnow()
        elif estado_nuevo == 'AUTORIZADA':
            solicitud.fecha_aprobacion_compras = datetime.utcnow()

        if auto_commit:
            db.session.commit()
        return solicitud

    @staticmethod
    def vincular_orden_compra(solicitud_id: int, orden_compra_id: int, usuario_id: int, auto_commit: bool = True) -> SolicitudCompra:
        solicitud = SolicitudCompra.query.get(solicitud_id)
        if not solicitud:
            raise ValueError("Solicitud de compra no encontrada")

        solicitud.orden_compra_id = orden_compra_id
        solicitud.actualizado_por_id = usuario_id

        if solicitud.estado == 'AUTORIZADA':
            ProcesoCompraService._validar_transicion(solicitud.estado, 'OC_GENERADA')
            solicitud.estado = 'OC_GENERADA'

        if auto_commit:
            db.session.commit()
        return solicitud

    @staticmethod
    def registrar_pago(solicitud_id: int, pago_data: dict, usuario_id: int, auto_commit: bool = True) -> PagoProveedor:
        solicitud = SolicitudCompra.query.get(solicitud_id)
        if not solicitud:
            raise ValueError("Solicitud de compra no encontrada")
        if not solicitud.orden_compra_id:
            raise ValueError("La solicitud no tiene una orden de compra vinculada")

        factura_id = pago_data.get('factura_id')
        if factura_id:
            factura = Factura.query.get(factura_id)
        else:
            factura = Factura.query.filter_by(orden_compra_id=solicitud.orden_compra_id).order_by(Factura.id.desc()).first()

        if not factura:
            raise ValueError("No hay factura asociada para registrar pago")

        monto_pagado = pago_data.get('monto_pagado')
        if monto_pagado is None:
            raise ValueError("monto_pagado es requerido")

        pago = PagoProveedor(
            factura_id=factura.id,
            proveedor_id=factura.proveedor_id,
            monto_pagado=monto_pagado,
            fecha_pago=pago_data.get('fecha_pago') or datetime.utcnow().date(),
            metodo_pago=pago_data.get('metodo_pago'),
            referencia_pago=pago_data.get('referencia_pago'),
            comprobante_ruta=pago_data.get('comprobante_ruta'),
            estado='Pagado',
            registrado_por_id=usuario_id
        )
        db.session.add(pago)

        if solicitud.estado == 'FACTURA_RECIBIDA':
            ProcesoCompraService._validar_transicion(solicitud.estado, 'PAGADA')
            solicitud.estado = 'PAGADA'
            solicitud.actualizado_por_id = usuario_id

        if auto_commit:
            db.session.commit()
        return pago

    @staticmethod
    def generar_orden_compra(
        solicitud_id: int,
        proveedor_id: int,
        numero_orden: str,
        usuario_id: int,
        observaciones: str = None,
        auto_commit: bool = True
    ) -> OrdenCompra:
        solicitud = SolicitudCompra.query.get(solicitud_id)
        if not solicitud:
            raise ValueError("Solicitud de compra no encontrada")
        if solicitud.estado != 'AUTORIZADA':
            raise ValueError("La solicitud debe estar AUTORIZADA para generar orden de compra")
        if solicitud.orden_compra_id:
            raise ValueError("La solicitud ya tiene una orden de compra vinculada")

        if OrdenCompra.query.filter_by(numero=numero_orden).first():
            raise ValueError("El número de orden ya existe")

        requisicion = solicitud.requisicion
        if not requisicion:
            raise ValueError("La solicitud no tiene requisición asociada")

        orden = OrdenCompra(
            numero=numero_orden,
            proveedor_id=proveedor_id,
            requisicion_id=requisicion.id,
            fecha_creacion=datetime.utcnow().date(),
            estado='Creada',
            estado_pago='Pendiente',
            total=0,
            creado_por_id=usuario_id,
            observaciones=observaciones or f"Generada desde solicitud de compra {solicitud.id}"
        )
        db.session.add(orden)
        db.session.flush()

        total = 0
        for detalle in requisicion.detalles:
            cantidad = float(detalle.cantidad_solicitada or 0)
            costo_unitario = float(detalle.producto.costo_unitario or 0) if detalle.producto else 0

            db.session.add(
                OrdenCompraDetalle(
                    orden_compra_id=orden.id,
                    producto_id=detalle.producto_id,
                    cantidad=cantidad,
                    costo_unitario=costo_unitario
                )
            )
            total += cantidad * costo_unitario

        orden.total = total
        solicitud.orden_compra_id = orden.id
        solicitud.actualizado_por_id = usuario_id
        ProcesoCompraService._validar_transicion(solicitud.estado, 'OC_GENERADA')
        solicitud.estado = 'OC_GENERADA'

        if auto_commit:
            db.session.commit()
        return orden
