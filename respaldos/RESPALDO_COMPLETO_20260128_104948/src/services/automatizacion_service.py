"""
Servicio de Automatización de Workflows
Almacén PINFRA v2.0

Automatiza procesos como:
- Crear OC automáticamente cuando requisición es aprobada
- Actualizar stock cuando factura se procesa
- Generar notificaciones de cambios
"""

from src.models import db
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Proveedor
from src.models.usuarios import Usuario
from src.models.inventario import Producto
from datetime import datetime, timedelta
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)


class AutomatizacionService:
    """Servicio para automatizar workflows del sistema"""

    @staticmethod
    def crear_oc_desde_requisicion(requisicion_id, proveedor_id=None, usuario_id=None):
        """
        Automatizar: Crear OC desde una Requisición aprobada

        Args:
            requisicion_id: ID de la requisición aprobada
            proveedor_id: ID del proveedor (si es None, se asigna automáticamente)
            usuario_id: Usuario que autoriza la creación

        Returns:
            {success: bool, orden_id: int, mensaje: str, errores: []}
        """
        try:
            # 1. Validar requisición
            requisicion = Requisicion.query.get(requisicion_id)
            if not requisicion:
                return {
                    "success": False,
                    "mensaje": "Requisición no encontrada",
                    "errores": [],
                }

            if requisicion.estado != "Aprobada":
                return {
                    "success": False,
                    "mensaje": f"Requisición debe estar 'Aprobada' (actual: {requisicion.estado})",
                    "errores": [],
                }

            # 2. Obtener detalles de requisición
            detalles = RequisicionDetalle.query.filter_by(
                requisicion_id=requisicion_id
            ).all()

            if not detalles:
                return {
                    "success": False,
                    "mensaje": "Requisición sin detalles/productos",
                    "errores": [],
                }

            # 3. Validar existencia de productos
            errores = []
            productos_validos = []

            for detalle in detalles:
                producto = Producto.query.get(detalle.producto_id)
                if not producto:
                    errores.append(f"Producto ID {detalle.producto_id} no existe")
                else:
                    productos_validos.append((detalle, producto))

            if not productos_validos:
                return {
                    "success": False,
                    "mensaje": "Ningún producto válido en la requisición",
                    "errores": errores,
                }

            # 4. Asignar proveedor automáticamente si no se especifica
            if proveedor_id is None:
                # Lógica: Usar el proveedor más económico o por defecto
                proveedor = Proveedor.query.filter_by(activo=True).first()
                if not proveedor:
                    return {
                        "success": False,
                        "mensaje": "No hay proveedores disponibles",
                        "errores": [],
                    }
                proveedor_id = proveedor.id
            else:
                proveedor = Proveedor.query.get(proveedor_id)
                if not proveedor:
                    return {
                        "success": False,
                        "mensaje": f"Proveedor ID {proveedor_id} no existe",
                        "errores": [],
                    }

            # 5. Generar número de OC automático
            ultima_oc = OrdenCompra.query.order_by(OrdenCompra.id.desc()).first()

            numero_secuencial = (ultima_oc.id if ultima_oc else 0) + 1
            fecha_hoy = datetime.now().strftime("%Y%m%d")
            numero_oc = f"OC-AUTO-{fecha_hoy}-{numero_secuencial:04d}"

            # 6. Calcular totales
            total_oc = Decimal("0.00")
            detalles_oc = []

            for detalle_req, producto in productos_validos:
                # Usar costo unitario del producto
                costo_unitario = producto.costo_unitario or Decimal("0.00")
                subtotal = Decimal(str(detalle_req.cantidad)) * costo_unitario
                total_oc += subtotal

                detalles_oc.append(
                    {
                        "producto_id": producto.id,
                        "cantidad": detalle_req.cantidad,
                        "costo_unitario": costo_unitario,
                    }
                )

            # 7. Crear OC
            fecha_estimada = datetime.now() + timedelta(
                days=proveedor.dias_entrega or 5
            )

            nueva_oc = OrdenCompra(
                numero=numero_oc,
                proveedor_id=proveedor_id,
                fecha_creacion=datetime.now().date(),
                fecha_estimada_entrega=fecha_estimada.date(),
                estado="Creada",
                total=total_oc,
                creado_por_id=usuario_id or 1,  # Usuario admin por defecto
                observaciones=f"Creada automáticamente desde Requisición #{requisicion.id}",
            )

            db.session.add(nueva_oc)
            db.session.flush()  # Para obtener el ID

            # 8. Agregar detalles a la OC
            for detalle_info in detalles_oc:
                detalle_oc = OrdenCompraDetalle(
                    orden_compra_id=nueva_oc.id,
                    producto_id=detalle_info["producto_id"],
                    cantidad=detalle_info["cantidad"],
                    costo_unitario=detalle_info["costo_unitario"],
                )
                db.session.add(detalle_oc)

            # 9. Guardar cambios
            db.session.commit()

            logger.info(
                f"OC {numero_oc} creada automáticamente desde Requisición #{requisicion.id}"
            )

            return {
                "success": True,
                "orden_id": nueva_oc.id,
                "numero_oc": numero_oc,
                "total": float(total_oc),
                "mensaje": f"OC {numero_oc} creada automáticamente",
                "errores": errores,
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Error creando OC automática: {str(e)}")
            return {
                "success": False,
                "mensaje": f"Error: {str(e)}",
                "errores": [str(e)],
            }

    @staticmethod
    def obtener_requisiciones_para_autocrear_oc():
        """
        Obtener todas las requisiciones aprobadas que aún no tienen OC asociada

        Returns:
            List[dict]: Requisiciones listas para convertir a OC
        """
        try:
            requisiciones = Requisicion.query.filter_by(estado="Aprobada").all()

            resultado = []
            for req in requisiciones:
                # Verificar si ya tiene OC
                oc_existe = OrdenCompra.query.filter_by(
                    # Buscar por observaciones que contengan el ID de requisición
                    observaciones=f"Creada automáticamente desde Requisición #{req.id}"
                ).first()

                if not oc_existe:
                    resultado.append(
                        {
                            "requisicion_id": req.id,
                            "numero": req.numero,
                            "fecha": req.fecha_solicitud.isoformat(),
                            "solicitante": (
                                req.solicitante_obj.nombre
                                if req.solicitante_obj
                                else "N/A"
                            ),
                            "cantidad_detalles": len(req.detalles),
                        }
                    )

            return resultado

        except Exception as e:
            logger.error(f"Error obteniendo requisiciones para OC: {str(e)}")
            return []

    @staticmethod
    def notificacion_cambio_estado(
        tabla, registro_id, estado_anterior, estado_nuevo, usuario_id
    ):
        """
        Registrar notificación de cambio de estado
        (Preparación para implementar notificaciones reales)

        Args:
            tabla: Nombre de tabla (requisiciones, ordenes_compra, etc)
            registro_id: ID del registro
            estado_anterior: Estado anterior
            estado_nuevo: Estado nuevo
            usuario_id: Usuario que hizo el cambio
        """
        try:
            notificacion = {
                "tabla": tabla,
                "registro_id": registro_id,
                "estado_anterior": estado_anterior,
                "estado_nuevo": estado_nuevo,
                "usuario_id": usuario_id,
                "timestamp": datetime.now().isoformat(),
            }

            logger.info(
                f"Notificación: {tabla} #{registro_id}: {estado_anterior} → {estado_nuevo}"
            )

            # TODO: Implementar envío de notificaciones reales (email, WebSocket, etc)
            return notificacion

        except Exception as e:
            logger.error(f"Error registrando notificación: {str(e)}")
            return None
