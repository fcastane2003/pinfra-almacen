"""
Servicio de Lógica FIFO para Requisiciones
Gestiona el consumo automático de lotes en orden FIFO al entregar requisiciones
"""

from src import db
from src.models.inventario import Lote, Producto
from src.models.requisiciones import (
    Requisicion,
    RequisicionDetalle,
    RequisicionDetalleLote,
)
from decimal import Decimal
from datetime import datetime


class ServicioFIFO:
    """
    Servicio que implementa la lógica FIFO para consumo de lotes.
    """

    @staticmethod
    def procesar_consumo_fifo(requisicion_id: int) -> dict:
        """
        Procesa el consumo FIFO de una requisición.

        Cuando una requisición se marca como Entregada:
        1. Obtiene todos los detalles de la requisición
        2. Para cada detalle de producto, obtiene los lotes en orden FIFO
        3. Asigna cantidades a lotes comenzando por los más antiguos
        4. Registra en RequisicionDetalleLote exactamente qué se consumió
        5. Actualiza cantidad_disponible en cada lote

        Args:
            requisicion_id: ID de la requisición a procesar

        Returns:
            dict con resultado del procesamiento
        """
        try:
            requisicion = Requisicion.query.get(requisicion_id)
            if not requisicion:
                return {"exitoso": False, "error": "Requisición no encontrada"}

            resultados = {
                "requisicion_id": requisicion_id,
                "detalles_procesados": [],
                "errores": [],
            }

            # Procesar cada detalle de la requisición
            for detalle in requisicion.detalles:
                try:
                    resultado_detalle = ServicioFIFO._procesar_detalle_fifo(
                        detalle, requisicion_id
                    )
                    resultados["detalles_procesados"].append(resultado_detalle)
                except Exception as e:
                    resultados["errores"].append(
                        {
                            "detalle_id": detalle.id,
                            "producto_id": detalle.producto_id,
                            "error": str(e),
                        }
                    )

            # Si hay errores, hacer rollback
            if resultados["errores"]:
                db.session.rollback()
                resultados["exitoso"] = False
                return resultados

            # Commit de todos los cambios
            db.session.commit()
            resultados["exitoso"] = True
            return resultados

        except Exception as e:
            db.session.rollback()
            return {"exitoso": False, "error": f"Error procesando FIFO: {str(e)}"}

    @staticmethod
    def _procesar_detalle_fifo(
        detalle: RequisicionDetalle, requisicion_id: int
    ) -> dict:
        """
        Procesa un detalle específico de requisición aplicando FIFO.

        Args:
            detalle: RequisicionDetalle a procesar
            requisicion_id: ID de la requisición padre

        Returns:
            dict con resultado del procesamiento de este detalle
        """
        producto_id = detalle.producto_id
        cantidad_total_requerida = detalle.cantidad_solicitada
        cantidad_faltante = Decimal(str(cantidad_total_requerida))
        orden_consumo = 1

        resultado = {
            "detalle_id": detalle.id,
            "producto_id": producto_id,
            "cantidad_solicitada": float(cantidad_total_requerida),
            "lotes_consumidos": [],
            "cantidad_total_entregada": Decimal("0"),
        }

        # Obtener lotes en orden FIFO (más antiguos primero)
        lotes = (
            Lote.query.filter_by(producto_id=producto_id)
            .filter(Lote.cantidad_disponible > 0)
            .order_by(Lote.fecha_entrada.asc())  # ⭐ ORDEN FIFO
            .all()
        )

        if not lotes:
            raise ValueError(f"No hay lotes disponibles para producto {producto_id}")

        # Consumir lotes hasta satisfacer la cantidad requerida
        for lote in lotes:
            if cantidad_faltante <= 0:
                break

            # Calcular cuánto tomar de este lote
            cantidad_a_consumir = min(cantidad_faltante, lote.cantidad_disponible)

            # Congelar el costo unitario del lote en este momento
            costo_unitario_lote = Decimal(str(lote.costo_unitario))
            costo_total_consumo = cantidad_a_consumir * costo_unitario_lote

            # Crear registro de consumo FIFO
            consumo = RequisicionDetalleLote(
                requisicion_id=requisicion_id,
                requisicion_detalle_id=detalle.id,
                producto_id=producto_id,
                lote_id=lote.id,
                cantidad_consumida=cantidad_a_consumir,
                costo_unitario=costo_unitario_lote,
                costo_total=costo_total_consumo,
                orden_consumo=orden_consumo,
                fecha_consumo=datetime.utcnow(),
            )
            db.session.add(consumo)

            # Actualizar cantidad disponible del lote
            lote.cantidad_disponible -= cantidad_a_consumir

            # Actualizar el detalle de la requisición
            detalle.cantidad_entregada += cantidad_a_consumir

            # 🔗 INTEGRACIÓN: Registrar en historial de reportes
            try:
                from src.services.servicio_reportes_valuacion import (
                    ServicioReportesValuacion,
                    ServicioAlertas,
                )

                ServicioReportesValuacion.registrar_consumo_historial(
                    lote_id=lote.id,
                    producto_id=producto_id,
                    requisicion_id=requisicion_id,
                    requisicion_detalle_id=detalle.id,
                    cantidad_consumida=cantidad_a_consumir,
                    costo_unitario=costo_unitario_lote,
                    orden_fifo=orden_consumo,
                    entregado_por_id=None,  # Se puede obtener del contexto si es necesario
                )

                # Verificar alertas para este producto
                ServicioAlertas.verificar_alertas_producto(producto_id)
            except Exception as e:
                # Log pero no fallar - el consumo FIFO continúa
                print(f"⚠️  Advertencia: Error registrando en reportes: {str(e)}")

            # Registrar en resultado
            resultado["lotes_consumidos"].append(
                {
                    "lote_id": lote.id,
                    "codigo_lote": lote.codigo_lote,
                    "fecha_entrada": str(lote.fecha_entrada),
                    "numero_oc": lote.numero_oc,
                    "numero_factura": lote.numero_factura,
                    "cantidad_consumida": float(cantidad_a_consumir),
                    "costo_unitario": float(costo_unitario_lote),
                    "costo_total": float(costo_total_consumo),
                    "orden_consumo": orden_consumo,
                }
            )

            # Actualizar variables
            cantidad_faltante -= cantidad_a_consumir
            resultado["cantidad_total_entregada"] += cantidad_a_consumir
            orden_consumo += 1

        # Validación: verificar si se pudo satisfacer la cantidad
        if cantidad_faltante > 0:
            raise ValueError(
                f"Stock insuficiente. Solicitado: {cantidad_total_requerida}, "
                f"disponible: {cantidad_total_requerida - cantidad_faltante}"
            )

        resultado["cantidad_entregada"] = float(resultado["cantidad_total_entregada"])
        resultado["cantidad_faltante"] = float(cantidad_faltante)

        return resultado

    @staticmethod
    def obtener_resumen_fifo_requisicion(requisicion_id: int) -> dict:
        """
        Obtiene un resumen del consumo FIFO de una requisición ya procesada.

        Args:
            requisicion_id: ID de la requisición

        Returns:
            dict con resumen detallado del consumo FIFO
        """
        requisicion = Requisicion.query.get(requisicion_id)
        if not requisicion:
            return {"error": "Requisición no encontrada"}

        consumos = (
            RequisicionDetalleLote.query.filter_by(requisicion_id=requisicion_id)
            .order_by(
                RequisicionDetalleLote.requisicion_detalle_id,
                RequisicionDetalleLote.orden_consumo,
            )
            .all()
        )

        resumen = {
            "requisicion_id": requisicion_id,
            "numero": requisicion.numero,
            "fecha_entrega": (
                str(requisicion.fecha_entrega) if requisicion.fecha_entrega else None
            ),
            "total_costo_fifo": Decimal("0"),
            "productos": {},
        }

        for consumo in consumos:
            producto_id = consumo.producto_id

            if producto_id not in resumen["productos"]:
                resumen["productos"][producto_id] = {
                    "producto_id": producto_id,
                    "producto_nombre": consumo.producto.nombre,
                    "cantidad_total": Decimal("0"),
                    "costo_total": Decimal("0"),
                    "lotes": [],
                }

            resumen["productos"][producto_id]["lotes"].append(
                {
                    "lote_id": consumo.lote_id,
                    "codigo_lote": consumo.lote.codigo_lote,
                    "numero_oc": consumo.lote.numero_oc,
                    "numero_factura": consumo.lote.numero_factura,
                    "fecha_entrada": str(consumo.lote.fecha_entrada),
                    "cantidad_consumida": float(consumo.cantidad_consumida),
                    "costo_unitario": float(consumo.costo_unitario),
                    "costo_total": float(consumo.costo_total),
                    "orden_consumo": consumo.orden_consumo,
                }
            )

            resumen["productos"][producto_id][
                "cantidad_total"
            ] += consumo.cantidad_consumida
            resumen["productos"][producto_id]["costo_total"] += consumo.costo_total
            resumen["total_costo_fifo"] += consumo.costo_total

        # Convertir Decimal a float para JSON
        for producto_data in resumen["productos"].values():
            producto_data["cantidad_total"] = float(producto_data["cantidad_total"])
            producto_data["costo_total"] = float(producto_data["costo_total"])

        resumen["total_costo_fifo"] = float(resumen["total_costo_fifo"])

        return resumen

    @staticmethod
    def obtener_disponibilidad_lotes(producto_id: int) -> list:
        """
        Obtiene la disponibilidad actual de lotes para un producto en orden FIFO.

        Args:
            producto_id: ID del producto

        Returns:
            Lista de lotes disponibles ordenados por fecha_entrada (FIFO)
        """
        lotes = (
            Lote.query.filter_by(producto_id=producto_id)
            .filter(Lote.cantidad_disponible > 0)
            .order_by(Lote.fecha_entrada.asc())
            .all()
        )

        return [
            {
                "lote_id": lote.id,
                "codigo_lote": lote.codigo_lote,
                "numero_oc": lote.numero_oc,
                "numero_factura": lote.numero_factura,
                "fecha_entrada": str(lote.fecha_entrada),
                "cantidad_disponible": float(lote.cantidad_disponible),
                "costo_unitario": float(lote.costo_unitario),
                "valor_lote": float(lote.cantidad_disponible * lote.costo_unitario),
                "fecha_vencimiento": (
                    str(lote.fecha_vencimiento) if lote.fecha_vencimiento else None
                ),
            }
            for lote in lotes
        ]
