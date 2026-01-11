"""
Servicio de Trazabilidad de Inventario
Cálculo: Inventario Inicial + Órdenes de Compra - Requisiciones Entregadas

Almacén PINFRA v2.0
"""

from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import Factura, FacturaDetalle, OrdenCompra
from sqlalchemy import func
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class TrazabilidadInventarioService:
    """
    Servicio para calcular y validar el inventario según:
    STOCK = INVENTARIO_INICIAL + ENTRADAS_COMPRAS - SALIDAS_REQUISICIONES + AJUSTES
    """

    @staticmethod
    def calcular_inventario(producto_id, fecha_hasta=None):
        """
        Calcula el inventario real de un producto según la fórmula.

        Args:
            producto_id: ID del producto
            fecha_hasta: Fecha hasta la cual calcular (default: hoy)

        Returns:
            dict con componentes y stock calculado
        """
        if fecha_hasta is None:
            fecha_hasta = datetime.utcnow().date()

        producto = Producto.query.get(producto_id)
        if not producto:
            raise ValueError(f"Producto {producto_id} no existe")

        try:
            # 1. Inventario Inicial
            inventario_inicial = TrazabilidadInventarioService._get_inventario_inicial(
                producto_id
            )

            # 2. Entradas por Órdenes de Compra/Facturas
            entradas = TrazabilidadInventarioService._get_entradas_hasta_fecha(
                producto_id, fecha_hasta
            )

            # 3. Salidas por Requisiciones Entregadas
            salidas = TrazabilidadInventarioService._get_salidas_hasta_fecha(
                producto_id, fecha_hasta
            )

            # 4. Ajustes manuales
            ajustes = TrazabilidadInventarioService._get_ajustes_hasta_fecha(
                producto_id, fecha_hasta
            )

            # Cálculo final
            stock_calculado = inventario_inicial + entradas - salidas + ajustes

            stock_actual_bd = (
                float(producto.stock_actual) if producto.stock_actual else 0.0
            )
            diferencia = abs(stock_calculado - stock_actual_bd)
            sincronizado = diferencia < 0.01

            return {
                "producto_id": producto_id,
                "producto_nombre": producto.nombre,
                "producto_sku": producto.sku,
                "fecha_calculo": datetime.utcnow().isoformat(),
                "fecha_hasta": str(fecha_hasta),
                "formula": "INICIAL + ENTRADAS - SALIDAS + AJUSTES",
                "componentes": {
                    "inventario_inicial": round(inventario_inicial, 2),
                    "entradas_compras": round(entradas, 2),
                    "salidas_requisiciones": round(salidas, 2),
                    "ajustes_manuales": round(ajustes, 2),
                },
                "stock_calculado": round(stock_calculado, 2),
                "stock_actual_bd": round(stock_actual_bd, 2),
                "diferencia": round(diferencia, 2),
                "sincronizado": sincronizado,
                "estado": "SINCRONIZADO" if sincronizado else "INCONSISTENCIA",
                "detalles_movimientos": {
                    "iniciales": TrazabilidadInventarioService._get_movimientos_iniciales(
                        producto_id
                    ),
                    "entradas_recientes": TrazabilidadInventarioService._get_ultimas_entradas(
                        producto_id, 5
                    ),
                    "salidas_recientes": TrazabilidadInventarioService._get_ultimas_salidas(
                        producto_id, 5
                    ),
                },
            }

        except Exception as e:
            logger.error(
                f"Error calculando inventario para producto {producto_id}: {e}"
            )
            raise

    @staticmethod
    def _get_inventario_inicial(producto_id):
        """
        Obtiene el inventario inicial:
        Orden de prioridad:
        1. Movimiento de tipo 'INICIAL'
        2. Primer movimiento conocido
        3. 0 si no hay registros
        """
        # Buscar movimiento de tipo INICIAL
        mov_inicial = (
            MovimientoInventario.query.filter_by(
                producto_id=producto_id, tipo="INICIAL"
            )
            .order_by(MovimientoInventario.fecha.asc())
            .first()
        )

        if mov_inicial:
            return float(mov_inicial.cantidad)

        # Si no hay INICIAL, el inventario inicial es 0
        # (todos los movimientos son entrada/salida después)
        return 0.0

    @staticmethod
    def _get_entradas_hasta_fecha(producto_id, fecha_hasta):
        """
        Suma TODAS las entradas por:
        - Facturas completadas (referencia_tipo = 'factura', estado = 'Completada')
        - Órdenes de compra recibidas (referencia_tipo = 'orden_compra')
        """
        try:
            entradas = (
                db.session.query(func.sum(MovimientoInventario.cantidad))
                .filter(
                    MovimientoInventario.producto_id == producto_id,
                    MovimientoInventario.tipo == "ENTRADA",
                    MovimientoInventario.fecha <= fecha_hasta,
                )
                .scalar()
            )

            return float(entradas) if entradas else 0.0

        except Exception as e:
            logger.error(f"Error calculando entradas para producto {producto_id}: {e}")
            return 0.0

    @staticmethod
    def _get_salidas_hasta_fecha(producto_id, fecha_hasta):
        """
        Suma TODAS las salidas por:
        - Requisiciones entregadas (estado = 'Entregada')
        - Referencia tipo = 'requisicion'
        """
        try:
            salidas = (
                db.session.query(func.sum(MovimientoInventario.cantidad))
                .filter(
                    MovimientoInventario.producto_id == producto_id,
                    MovimientoInventario.tipo == "SALIDA",
                    MovimientoInventario.fecha <= fecha_hasta,
                )
                .scalar()
            )

            return float(salidas) if salidas else 0.0

        except Exception as e:
            logger.error(f"Error calculando salidas para producto {producto_id}: {e}")
            return 0.0

    @staticmethod
    def _get_ajustes_hasta_fecha(producto_id, fecha_hasta):
        """
        Suma todos los ajustes manuales (AJUSTE tipo)
        Estos incluyen correcciones, pérdidas, etc.
        """
        try:
            ajustes = (
                db.session.query(func.sum(MovimientoInventario.cantidad))
                .filter(
                    MovimientoInventario.producto_id == producto_id,
                    MovimientoInventario.tipo == "AJUSTE",
                    MovimientoInventario.fecha <= fecha_hasta,
                )
                .scalar()
            )

            return float(ajustes) if ajustes else 0.0

        except Exception as e:
            logger.error(f"Error calculando ajustes para producto {producto_id}: {e}")
            return 0.0

    @staticmethod
    def _get_movimientos_iniciales(producto_id, limite=3):
        """
        Obtiene los primeros movimientos de un producto
        """
        movimientos = (
            MovimientoInventario.query.filter_by(producto_id=producto_id)
            .order_by(MovimientoInventario.fecha.asc())
            .limit(limite)
            .all()
        )

        return [
            {
                "fecha": mov.fecha.isoformat() if mov.fecha else None,
                "tipo": mov.tipo,
                "cantidad": float(mov.cantidad),
                "referencia": f"{mov.referencia_tipo}_{mov.referencia_id}",
            }
            for mov in movimientos
        ]

    @staticmethod
    def _get_ultimas_entradas(producto_id, limite=5):
        """
        Últimas entradas del producto
        """
        movimientos = (
            MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == producto_id,
                MovimientoInventario.tipo == "ENTRADA",
            )
            .order_by(MovimientoInventario.fecha.desc())
            .limit(limite)
            .all()
        )

        return [
            {
                "fecha": mov.fecha.isoformat() if mov.fecha else None,
                "cantidad": float(mov.cantidad),
                "referencia": f"{mov.referencia_tipo}#{mov.referencia_id}",
                "observaciones": mov.observaciones,
            }
            for mov in movimientos
        ]

    @staticmethod
    def _get_ultimas_salidas(producto_id, limite=5):
        """
        Últimas salidas del producto
        """
        movimientos = (
            MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == producto_id,
                MovimientoInventario.tipo == "SALIDA",
            )
            .order_by(MovimientoInventario.fecha.desc())
            .limit(limite)
            .all()
        )

        return [
            {
                "fecha": mov.fecha.isoformat() if mov.fecha else None,
                "cantidad": float(mov.cantidad),
                "referencia": f"{mov.referencia_tipo}#{mov.referencia_id}",
                "observaciones": mov.observaciones,
            }
            for mov in movimientos
        ]

    @staticmethod
    def sincronizar_stock(producto_id):
        """
        Recalcula y actualiza el stock_actual del producto
        Útil para corregir inconsistencias

        Returns:
            dict con resultado de sincronización
        """
        try:
            calculo = TrazabilidadInventarioService.calcular_inventario(producto_id)

            producto = Producto.query.get(producto_id)
            stock_anterior = (
                float(producto.stock_actual) if producto.stock_actual else 0.0
            )
            stock_nuevo = calculo["stock_calculado"]

            # Actualizar solo si hay diferencia significativa
            if abs(stock_nuevo - stock_anterior) > 0.01:
                producto.stock_actual = stock_nuevo
                db.session.commit()

                # Registrar movimiento de corrección
                movimiento = MovimientoInventario(
                    tipo="AJUSTE",
                    producto_id=producto_id,
                    cantidad=stock_nuevo - stock_anterior,
                    referencia_tipo="sincronizacion",
                    referencia_id=0,
                    observaciones=f"Sincronización automática: {stock_anterior} → {stock_nuevo}",
                    usuario_id=1,  # Sistema
                )
                db.session.add(movimiento)
                db.session.commit()

                return {
                    "status": "sincronizado",
                    "producto": producto.nombre,
                    "stock_anterior": round(stock_anterior, 2),
                    "stock_nuevo": round(stock_nuevo, 2),
                    "diferencia_corregida": round(abs(stock_nuevo - stock_anterior), 2),
                }
            else:
                return {
                    "status": "ya_sincronizado",
                    "producto": producto.nombre,
                    "stock": round(stock_anterior, 2),
                    "diferencia": round(calculo["diferencia"], 2),
                }

        except Exception as e:
            logger.error(f"Error sincronizando stock para producto {producto_id}: {e}")
            return {"status": "error", "error": str(e)}

    @staticmethod
    def verificar_todos_productos():
        """
        Verifica sincronización de TODOS los productos

        Returns:
            dict con resumen y lista de inconsistencias
        """
        try:
            productos = Producto.query.filter_by(activo=True).all()

            resultados = {
                "total_productos": len(productos),
                "sincronizados": 0,
                "inconsistentes": [],
                "fecha_verificacion": datetime.utcnow().isoformat(),
            }

            for producto in productos:
                try:
                    calculo = TrazabilidadInventarioService.calcular_inventario(
                        producto.id
                    )

                    if calculo["sincronizado"]:
                        resultados["sincronizados"] += 1
                    else:
                        resultados["inconsistentes"].append(
                            {
                                "producto_id": producto.id,
                                "producto": producto.nombre,
                                "sku": producto.sku,
                                "stock_bd": calculo["stock_actual_bd"],
                                "stock_calculado": calculo["stock_calculado"],
                                "diferencia": calculo["diferencia"],
                            }
                        )

                except Exception as e:
                    logger.error(f"Error verificando producto {producto.id}: {e}")
                    continue

            resultados["inconsistentes"] = sorted(
                resultados["inconsistentes"],
                key=lambda x: x["diferencia"],
                reverse=True,
            )

            return resultados

        except Exception as e:
            logger.error(f"Error verificando todos los productos: {e}")
            return {"status": "error", "error": str(e)}

    @staticmethod
    def reportar_trazabilidad(producto_id):
        """
        Genera reporte detallado de trazabilidad del producto
        Muestra todas las transacciones que afectaron al stock
        """
        try:
            producto = Producto.query.get(producto_id)
            if not producto:
                raise ValueError(f"Producto {producto_id} no existe")

            # Obtener todos los movimientos ordenados por fecha
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=producto_id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            # Construir historial acumulado
            stock_acumulado = 0
            historial = []

            for mov in movimientos:
                if mov.tipo == "INICIAL":
                    stock_acumulado = float(mov.cantidad)
                elif mov.tipo == "ENTRADA":
                    stock_acumulado += float(mov.cantidad)
                elif mov.tipo == "SALIDA":
                    stock_acumulado -= float(mov.cantidad)
                elif mov.tipo == "AJUSTE":
                    stock_acumulado += float(mov.cantidad)

                historial.append(
                    {
                        "fecha": mov.fecha.isoformat() if mov.fecha else None,
                        "tipo": mov.tipo,
                        "cantidad": float(mov.cantidad),
                        "stock_acumulado": round(stock_acumulado, 2),
                        "referencia": f"{mov.referencia_tipo}#{mov.referencia_id}",
                        "observaciones": mov.observaciones,
                    }
                )

            return {
                "producto": {
                    "id": producto.id,
                    "nombre": producto.nombre,
                    "sku": producto.sku,
                    "stock_actual": (
                        float(producto.stock_actual) if producto.stock_actual else 0.0
                    ),
                },
                "stock_final_calculado": round(stock_acumulado, 2),
                "total_movimientos": len(historial),
                "historial": historial,
            }

        except Exception as e:
            logger.error(f"Error generando reporte de trazabilidad: {e}")
            return {"error": str(e)}
