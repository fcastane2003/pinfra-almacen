"""
Servicio para operaciones en lote (TAREA 4)
Permite cambiar estado de múltiples registros simultáneamente
"""

import logging
from datetime import datetime
from src.models import db
from src.models.requisiciones import Requisicion, RequisicionEstado
from src.models.compras import OrdenCompra
from src.models.inventario import Producto

logger = logging.getLogger(__name__)


class BulkOperationsService:
    """Servicio centralizado para operaciones en lote"""

    @staticmethod
    def cambiar_estado_requisiciones(
        ids_requisiciones, nuevo_estado, usuario_id, observaciones=None
    ):
        """
        Cambia el estado de múltiples requisiciones simultáneamente

        Args:
            ids_requisiciones: Lista de IDs de requisiciones [1, 2, 3, ...]
            nuevo_estado: Nuevo estado a asignar ('Aprobada', 'Rechazada', 'En Compra', etc)
            usuario_id: ID del usuario realizando la acción
            observaciones: Observaciones opcionales para la acción

        Returns:
            {
                'exito': bool,
                'mensaje': str,
                'procesadas': int,
                'errores': int,
                'detalles': [
                    {'id': 1, 'numero': 'REQ-001', 'estado_anterior': 'Pendiente', 'estado_nuevo': 'Aprobada', 'exito': True},
                    ...
                ]
            }
        """
        try:
            if not ids_requisiciones or len(ids_requisiciones) == 0:
                return {
                    "exito": False,
                    "mensaje": "No se especificaron requisiciones para procesar",
                    "procesadas": 0,
                    "errores": 0,
                    "detalles": [],
                }

            # Validar que el nuevo estado es válido
            estados_validos = [
                "Pendiente",
                "Aprobada",
                "Rechazada",
                "En Compra",
                "Completada",
                "Cancelada",
            ]
            if nuevo_estado not in estados_validos:
                return {
                    "exito": False,
                    "mensaje": f'Estado inválido: {nuevo_estado}. Estados válidos: {", ".join(estados_validos)}',
                    "procesadas": 0,
                    "errores": 0,
                    "detalles": [],
                }

            procesadas = 0
            errores = 0
            detalles = []

            # Procesar cada requisición
            for req_id in ids_requisiciones:
                try:
                    requisicion = Requisicion.query.get(req_id)

                    if not requisicion:
                        detalles.append(
                            {
                                "id": req_id,
                                "numero": "N/A",
                                "estado_anterior": "N/A",
                                "estado_nuevo": nuevo_estado,
                                "exito": False,
                                "error": f"Requisición {req_id} no encontrada",
                            }
                        )
                        errores += 1
                        continue

                    # Guardar estado anterior
                    estado_anterior = requisicion.estado

                    # Validar transición de estado
                    if not BulkOperationsService._validar_transicion_estado(
                        estado_anterior, nuevo_estado
                    ):
                        detalles.append(
                            {
                                "id": req_id,
                                "numero": requisicion.numero_requisicion,
                                "estado_anterior": estado_anterior,
                                "estado_nuevo": nuevo_estado,
                                "exito": False,
                                "error": f"Transición no permitida: {estado_anterior} → {nuevo_estado}",
                            }
                        )
                        errores += 1
                        continue

                    # Cambiar estado
                    requisicion.estado = nuevo_estado
                    requisicion.fecha_actualizacion = datetime.now()

                    # Registrar cambio en historial
                    registro_estado = RequisicionEstado(
                        requisicion_id=requisicion.id,
                        estado_anterior=estado_anterior,
                        estado_nuevo=nuevo_estado,
                        usuario_id=usuario_id,
                        fecha_cambio=datetime.now(),
                        observaciones=observaciones
                        or f"Cambio en lote de {len(ids_requisiciones)} requisiciones",
                    )

                    db.session.add(registro_estado)

                    detalles.append(
                        {
                            "id": req_id,
                            "numero": requisicion.numero_requisicion,
                            "estado_anterior": estado_anterior,
                            "estado_nuevo": nuevo_estado,
                            "exito": True,
                        }
                    )

                    procesadas += 1
                    logger.info(
                        f"Requisición {requisicion.numero_requisicion}: {estado_anterior} → {nuevo_estado}"
                    )

                except Exception as e:
                    errores += 1
                    detalles.append(
                        {
                            "id": req_id,
                            "numero": "N/A",
                            "estado_anterior": "N/A",
                            "estado_nuevo": nuevo_estado,
                            "exito": False,
                            "error": str(e),
                        }
                    )
                    logger.error(f"Error procesando requisición {req_id}: {str(e)}")

            # Aplicar cambios (transacción)
            db.session.commit()

            mensaje = f"Se actualizaron {procesadas} de {len(ids_requisiciones)} requisiciones"
            if errores > 0:
                mensaje += f" ({errores} con error)"

            return {
                "exito": errores == 0,
                "mensaje": mensaje,
                "procesadas": procesadas,
                "errores": errores,
                "detalles": detalles,
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Error en cambio de estado en lote: {str(e)}")
            return {
                "exito": False,
                "mensaje": f"Error procesando cambio de estado: {str(e)}",
                "procesadas": 0,
                "errores": len(ids_requisiciones),
                "detalles": [],
            }

    @staticmethod
    def cambiar_estado_ordenes_compra(
        ids_ordenes, nuevo_estado, usuario_id, observaciones=None
    ):
        """
        Cambia el estado de múltiples órdenes de compra simultáneamente

        Args:
            ids_ordenes: Lista de IDs de órdenes [1, 2, 3, ...]
            nuevo_estado: Nuevo estado ('Pendiente', 'Aprobada', 'Entregada', 'Cancelada', 'Facturada')
            usuario_id: ID del usuario realizando la acción
            observaciones: Observaciones opcionales

        Returns: Resultado similar a cambiar_estado_requisiciones
        """
        try:
            if not ids_ordenes or len(ids_ordenes) == 0:
                return {
                    "exito": False,
                    "mensaje": "No se especificaron órdenes para procesar",
                    "procesadas": 0,
                    "errores": 0,
                    "detalles": [],
                }

            # Validar estado
            estados_validos = [
                "Pendiente",
                "Aprobada",
                "Entregada",
                "Cancelada",
                "Facturada",
            ]
            if nuevo_estado not in estados_validos:
                return {
                    "exito": False,
                    "mensaje": f"Estado inválido: {nuevo_estado}",
                    "procesadas": 0,
                    "errores": 0,
                    "detalles": [],
                }

            procesadas = 0
            errores = 0
            detalles = []

            for oc_id in ids_ordenes:
                try:
                    orden = OrdenCompra.query.get(oc_id)

                    if not orden:
                        detalles.append(
                            {
                                "id": oc_id,
                                "numero": "N/A",
                                "estado_anterior": "N/A",
                                "estado_nuevo": nuevo_estado,
                                "exito": False,
                                "error": f"Orden {oc_id} no encontrada",
                            }
                        )
                        errores += 1
                        continue

                    estado_anterior = orden.estado

                    # Validar transición
                    if not BulkOperationsService._validar_transicion_oc(
                        estado_anterior, nuevo_estado
                    ):
                        detalles.append(
                            {
                                "id": oc_id,
                                "numero": orden.numero_oc,
                                "estado_anterior": estado_anterior,
                                "estado_nuevo": nuevo_estado,
                                "exito": False,
                                "error": f"Transición no permitida: {estado_anterior} → {nuevo_estado}",
                            }
                        )
                        errores += 1
                        continue

                    # Cambiar estado
                    orden.estado = nuevo_estado
                    orden.fecha_actualizacion = datetime.now()

                    detalles.append(
                        {
                            "id": oc_id,
                            "numero": orden.numero_oc,
                            "estado_anterior": estado_anterior,
                            "estado_nuevo": nuevo_estado,
                            "exito": True,
                        }
                    )

                    procesadas += 1
                    logger.info(
                        f"Orden {orden.numero_oc}: {estado_anterior} → {nuevo_estado}"
                    )

                except Exception as e:
                    errores += 1
                    detalles.append(
                        {
                            "id": oc_id,
                            "numero": "N/A",
                            "estado_anterior": "N/A",
                            "estado_nuevo": nuevo_estado,
                            "exito": False,
                            "error": str(e),
                        }
                    )
                    logger.error(f"Error procesando orden {oc_id}: {str(e)}")

            db.session.commit()

            mensaje = f"Se actualizaron {procesadas} de {len(ids_ordenes)} órdenes"
            if errores > 0:
                mensaje += f" ({errores} con error)"

            return {
                "exito": errores == 0,
                "mensaje": mensaje,
                "procesadas": procesadas,
                "errores": errores,
                "detalles": detalles,
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Error en cambio de estado de órdenes: {str(e)}")
            return {
                "exito": False,
                "mensaje": f"Error procesando: {str(e)}",
                "procesadas": 0,
                "errores": len(ids_ordenes),
                "detalles": [],
            }

    @staticmethod
    def cambiar_stock_productos(operaciones, usuario_id, observaciones=None):
        """
        Realiza múltiples operaciones de stock en lote

        Args:
            operaciones: Lista de operaciones
            [
                {'producto_id': 1, 'cantidad': 10, 'tipo': 'Entrada'},
                {'producto_id': 2, 'cantidad': 5, 'tipo': 'Salida'},
                ...
            ]
            usuario_id: ID del usuario
            observaciones: Observaciones

        Returns: Resultado de operaciones
        """
        try:
            if not operaciones:
                return {
                    "exito": False,
                    "mensaje": "No se especificaron operaciones",
                    "procesadas": 0,
                    "errores": 0,
                    "detalles": [],
                }

            procesadas = 0
            errores = 0
            detalles = []

            tipos_validos = ["Entrada", "Salida", "Ajuste", "Devolución"]

            for op in operaciones:
                try:
                    producto_id = op.get("producto_id")
                    cantidad = op.get("cantidad")
                    tipo = op.get("tipo")

                    if not all([producto_id, cantidad, tipo]):
                        errores += 1
                        detalles.append(
                            {
                                "producto_id": producto_id,
                                "tipo": tipo,
                                "cantidad": cantidad,
                                "exito": False,
                                "error": "Faltaron parámetros requeridos",
                            }
                        )
                        continue

                    if tipo not in tipos_validos:
                        errores += 1
                        detalles.append(
                            {
                                "producto_id": producto_id,
                                "tipo": tipo,
                                "cantidad": cantidad,
                                "exito": False,
                                "error": f'Tipo inválido. Válidos: {", ".join(tipos_validos)}',
                            }
                        )
                        continue

                    # Obtener producto
                    producto = Producto.query.get(producto_id)
                    if not producto:
                        errores += 1
                        detalles.append(
                            {
                                "producto_id": producto_id,
                                "tipo": tipo,
                                "cantidad": cantidad,
                                "exito": False,
                                "error": f"Producto {producto_id} no encontrado",
                            }
                        )
                        continue

                    # Actualizar stock
                    stock_anterior = producto.stock_actual

                    if tipo == "Entrada":
                        producto.stock_actual += cantidad
                    elif tipo == "Salida":
                        if producto.stock_actual < cantidad:
                            raise ValueError(
                                f"Stock insuficiente. Disponible: {producto.stock_actual}"
                            )
                        producto.stock_actual -= cantidad
                    elif tipo in ["Ajuste", "Devolución"]:
                        producto.stock_actual += cantidad

                    # Registrar movimiento
                    from src.models.inventario import MovimientoInventario

                    movimiento = MovimientoInventario(
                        producto_id=producto_id,
                        tipo_movimiento=tipo,
                        cantidad=cantidad,
                        stock_anterior=stock_anterior,
                        stock_posterior=producto.stock_actual,
                        usuario_id=usuario_id,
                        fecha_movimiento=datetime.now(),
                        observaciones=observaciones
                        or f"Operación en lote de {len(operaciones)} movimientos",
                    )
                    db.session.add(movimiento)

                    detalles.append(
                        {
                            "producto_id": producto_id,
                            "codigo": producto.codigo_producto,
                            "tipo": tipo,
                            "cantidad": cantidad,
                            "stock_anterior": stock_anterior,
                            "stock_posterior": producto.stock_actual,
                            "exito": True,
                        }
                    )

                    procesadas += 1
                    logger.info(
                        f"Producto {producto.codigo_producto}: {tipo} {cantidad} unidades"
                    )

                except Exception as e:
                    errores += 1
                    detalles.append(
                        {
                            "producto_id": op.get("producto_id"),
                            "tipo": op.get("tipo"),
                            "cantidad": op.get("cantidad"),
                            "exito": False,
                            "error": str(e),
                        }
                    )
                    logger.error(f"Error procesando operación: {str(e)}")

            db.session.commit()

            mensaje = f"Se procesaron {procesadas} de {len(operaciones)} operaciones"
            if errores > 0:
                mensaje += f" ({errores} con error)"

            return {
                "exito": errores == 0,
                "mensaje": mensaje,
                "procesadas": procesadas,
                "errores": errores,
                "detalles": detalles,
            }

        except Exception as e:
            db.session.rollback()
            logger.error(f"Error en operaciones de stock: {str(e)}")
            return {
                "exito": False,
                "mensaje": f"Error procesando operaciones: {str(e)}",
                "procesadas": 0,
                "errores": len(operaciones),
                "detalles": [],
            }

    # ========================================================================
    # MÉTODOS PRIVADOS DE VALIDACIÓN
    # ========================================================================

    @staticmethod
    def _validar_transicion_estado(estado_actual, estado_nuevo):
        """Valida si la transición de estado es permitida"""
        # Definir transiciones permitidas
        transiciones_permitidas = {
            "Pendiente": ["Aprobada", "Rechazada", "Cancelada"],
            "Aprobada": ["En Compra", "Rechazada", "Cancelada"],
            "En Compra": ["Completada", "Cancelada"],
            "Rechazada": [],  # Terminal
            "Completada": [],  # Terminal
            "Cancelada": [],  # Terminal
        }

        if estado_actual not in transiciones_permitidas:
            return False

        return estado_nuevo in transiciones_permitidas[estado_actual]

    @staticmethod
    def _validar_transicion_oc(estado_actual, estado_nuevo):
        """Valida transiciones de órdenes de compra"""
        transiciones_permitidas = {
            "Pendiente": ["Aprobada", "Cancelada"],
            "Aprobada": ["Entregada", "Facturada", "Cancelada"],
            "Entregada": ["Facturada", "Cancelada"],
            "Facturada": [],  # Terminal
            "Cancelada": [],  # Terminal
        }

        if estado_actual not in transiciones_permitidas:
            return False

        return estado_nuevo in transiciones_permitidas[estado_actual]
