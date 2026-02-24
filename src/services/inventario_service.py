"""

Servicio de Inventario - Políticas y Lógica de Negocio

Almacén PINFRA v2.0

"""

from src.models import db

from src.models.inventario import (
    Producto,
    PoliticasInventario,
    MovimientoInventario,
    Lote,
)

from src.models.alertas import Alerta

from datetime import datetime, timedelta

import logging


logger = logging.getLogger(__name__)


class InventarioService:
    """Servicio para gestión de inventario y políticas"""

    @staticmethod
    def get_politicas_activas():
        """Obtener políticas activas"""

        return PoliticasInventario.query.filter_by(activo=True).first()

    @staticmethod
    def verificar_stock_bajo():
        """Verificar productos con stock bajo y generar alertas"""

        try:

            politicas = InventarioService.get_politicas_activas()

            if not politicas or not politicas.alerta_stock_bajo:

                return

            productos_bajo = Producto.query.filter(
                Producto.stock_actual <= Producto.stock_minimo, Producto.activo == True
            ).all()

            for producto in productos_bajo:

                # Verificar si ya existe alerta activa

                alerta_existente = Alerta.query.filter_by(
                    tipo="stock_bajo", producto_id=producto.id, estado="activa"
                ).first()

                if not alerta_existente:

                    alerta = Alerta(
                        tipo="stock_bajo",
                        titulo=f"Stock bajo: {producto.nombre}",
                        descripcion=f"El producto {producto.nombre} tiene stock actual de {producto.stock_actual}, por debajo del mínimo ({producto.stock_minimo})",
                        prioridad="alta",
                        producto_id=producto.id,
                        estado="activa",
                    )

                    db.session.add(alerta)

            db.session.commit()

        except Exception as e:

            logger.error(f"Error verificando stock bajo: {e}")

    @staticmethod
    def verificar_vencimientos():
        """Verificar lotes próximos a vencer"""

        try:

            politicas = InventarioService.get_politicas_activas()

            if not politicas or not politicas.alerta_vencimiento:

                return

            fecha_limite = datetime.utcnow().date() + timedelta(
                days=politicas.dias_anticipacion_vencimiento
            )

            lotes_vencimiento = Lote.query.filter(
                Lote.fecha_vencimiento <= fecha_limite, Lote.cantidad_disponible > 0
            ).all()

            for lote in lotes_vencimiento:

                alerta_existente = Alerta.query.filter_by(
                    tipo="vencimiento", producto_id=lote.producto_id, estado="activa"
                ).first()

                if not alerta_existente:

                    alerta = Alerta(
                        tipo="vencimiento",
                        titulo=f"Lote próximo a vencer: {lote.producto.nombre}",
                        descripcion=f"El lote {lote.codigo_lote} del producto {lote.producto.nombre} vence el {lote.fecha_vencimiento}",
                        prioridad="media",
                        producto_id=lote.producto_id,
                        estado="activa",
                    )

                    db.session.add(alerta)

            db.session.commit()

        except Exception as e:

            logger.error(f"Error verificando vencimientos: {e}")

    @staticmethod
    def aplicar_politica_rotacion(producto_id, cantidad_requerida):
        """Aplicar política de rotación (PEPS/UEPS) para salida de inventario"""

        politicas = InventarioService.get_politicas_activas()

        politica = politicas.politica_rotacion if politicas else "PEPS"

        if politica == "PEPS":

            # First In, First Out

            orden = Lote.fecha_entrada.asc()

        elif politica == "UEPS":

            # Last In, First Out

            orden = Lote.fecha_entrada.desc()

        else:

            orden = Lote.fecha_entrada.asc()

        lotes = (
            Lote.query.filter(
                Lote.producto_id == producto_id, Lote.cantidad_disponible > 0
            )
            .order_by(orden)
            .all()
        )

        lotes_utilizados = []

        cantidad_restante = cantidad_requerida

        for lote in lotes:

            if cantidad_restante <= 0:

                break

            cantidad_a_usar = min(cantidad_restante, lote.cantidad_disponible)

            lote.cantidad_disponible -= cantidad_a_usar

            cantidad_restante -= cantidad_a_usar

            lotes_utilizados.append(
                {
                    "lote_id": lote.id,
                    "codigo_lote": lote.codigo_lote,
                    "cantidad": float(cantidad_a_usar),
                    "costo_unitario": float(lote.costo_unitario),
                    "asignado_en": datetime.utcnow().isoformat(),
                }
            )

        return lotes_utilizados, cantidad_restante == 0

    @staticmethod
    def crear_movimiento(
        tipo,
        producto_id,
        cantidad,
        usuario_id,
        lote_id=None,
        referencia_tipo=None,
        referencia_id=None,
        observaciones=None,
    ):
        """Crear movimiento de inventario"""

        movimiento = MovimientoInventario(
            tipo=tipo,
            producto_id=producto_id,
            lote_id=lote_id,
            cantidad=cantidad,
            usuario_id=usuario_id,
            referencia_tipo=referencia_tipo,
            referencia_id=referencia_id,
            observaciones=observaciones,
        )

        # Actualizar stock del producto

        producto = Producto.query.get(producto_id)

        if tipo == "ENTRADA":

            producto.stock_actual += cantidad

        elif tipo == "SALIDA":

            producto.stock_actual -= cantidad

        db.session.add(movimiento)

        db.session.commit()

        return movimiento

    @staticmethod
    def initialize():
        """Inicializar políticas de inventario por defecto"""

        try:

            # Verificar si ya existen políticas activas

            politicas_existentes = PoliticasInventario.query.first()

            if politicas_existentes:

                logger.info("Políticas de inventario ya existen")

                db.session.commit()  # Commit la transacción para evitar ROLLBACK

                return

            # Crear políticas por defecto

            politicas_default = PoliticasInventario(
                nombre="Políticas por Defecto",
                descripcion="Políticas de inventario estándar del sistema",
                alerta_stock_bajo=True,
                alerta_vencimiento=True,
                dias_anticipacion_vencimiento=30,
                politica_rotacion="PEPS",  # First In, First Out
                activo=True,
            )

            db.session.add(politicas_default)

            db.session.commit()

            logger.info("Políticas de inventario inicializadas correctamente")

        except Exception as e:

            logger.error(f"Error inicializando políticas de inventario: {e}")

            db.session.rollback()
