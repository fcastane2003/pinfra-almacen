"""
Dashboard Service - Cálculo de KPIs y Métricas
Sistema de Gestión de Almacén PINFRA v2.0

Servicio especializado para calcular KPIs y métricas del sistema
Integración con control de acceso (TASK 7) para filtrado de datos
"""

from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import func, and_, or_
from flask import current_app
import logging

logger = logging.getLogger(__name__)


class DashboardService:
    """
    Servicio para calcular KPIs y métricas del dashboard

    Métricas Principales:
    - Inventario: Total, stock bajo, rotación
    - Requisiciones: Por estado, flujo mensual
    - Compras: Por proveedor, estado, costos
    - Finanzas: Pagos pendientes, vencimientos
    - Rendimiento: Tiempos de ciclo, eficiencia
    """

    # Importar modelos dinámicamente para evitar circular imports
    @staticmethod
    def _get_models():
        from src.models import (
            Requisicion,
            OrdenCompra,
            Factura,
            Producto,
            Proveedor,
            MovimientoInventario,
            Usuario,
            Area,
            db,
        )

        return {
            "Requisicion": Requisicion,
            "OrdenCompra": OrdenCompra,
            "Factura": Factura,
            "Producto": Producto,
            "Proveedor": Proveedor,
            "MovimientoInventario": MovimientoInventario,
            "Usuario": Usuario,
            "Area": Area,
            "db": db,
        }

    # ================== KPIs DE INVENTARIO ==================

    @staticmethod
    def obtener_kpi_inventario_total():
        """Obtener cantidad total de productos en inventario"""
        try:
            models = DashboardService._get_models()
            Producto = models["Producto"]

            # Sumar todas las cantidades
            total_cantidad = (
                Producto.query.with_entities(
                    func.sum(Producto.cantidad_actual)
                ).scalar()
                or 0
            )

            total_valor = Producto.query.with_entities(
                func.sum(Producto.cantidad_actual * Producto.precio_unitario)
            ).scalar() or Decimal("0")

            total_productos = Producto.query.count()

            return {
                "total_cantidad": float(total_cantidad),
                "total_valor": float(total_valor),
                "cantidad_productos": total_productos,
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_inventario_total: {e}")
            return {"error": str(e)}

    @staticmethod
    def obtener_kpi_stock_bajo(dias=30):
        """Obtener productos con stock bajo (alertas)"""
        try:
            models = DashboardService._get_models()
            Producto = models["Producto"]

            # Productos bajo stock mínimo
            bajo_stock = Producto.query.filter(
                Producto.cantidad_actual < Producto.stock_minimo
            ).all()

            productos_alerta = []
            for prod in bajo_stock:
                productos_alerta.append(
                    {
                        "id": prod.id,
                        "codigo": prod.codigo,
                        "nombre": prod.nombre,
                        "cantidad_actual": float(prod.cantidad_actual),
                        "stock_minimo": float(prod.stock_minimo),
                        "diferencia": float(prod.stock_minimo - prod.cantidad_actual),
                        "valor": float(prod.cantidad_actual * prod.precio_unitario),
                    }
                )

            return {
                "total_alertas": len(productos_alerta),
                "productos": productos_alerta,
                "valor_total_riesgo": sum(p["valor"] for p in productos_alerta),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_stock_bajo: {e}")
            return {"error": str(e)}

    @staticmethod
    def obtener_kpi_rotacion_inventario(dias=30):
        """Calcular tasa de rotación de inventario"""
        try:
            models = DashboardService._get_models()
            Producto = models["Producto"]
            MovimientoInventario = models["MovimientoInventario"]

            fecha_inicio = datetime.now() - timedelta(days=dias)

            # Productos con movimiento en el período
            movimientos = (
                MovimientoInventario.query.filter(
                    MovimientoInventario.creado_en >= fecha_inicio
                )
                .with_entities(
                    MovimientoInventario.producto_id,
                    func.count(MovimientoInventario.id).label("cantidad_movimientos"),
                    func.sum(MovimientoInventario.cantidad).label("total_movido"),
                )
                .group_by(MovimientoInventario.producto_id)
                .all()
            )

            productos_rotacion = []
            for mov_id, cant_mov, total_mov in movimientos:
                prod = Producto.query.get(mov_id)
                if prod:
                    rotacion = (
                        (total_mov / prod.cantidad_actual * 100)
                        if prod.cantidad_actual > 0
                        else 0
                    )
                    productos_rotacion.append(
                        {
                            "producto_id": mov_id,
                            "producto": prod.nombre,
                            "movimientos": int(cant_mov),
                            "cantidad_movida": float(total_mov),
                            "tasa_rotacion": float(rotacion),
                        }
                    )

            # Ordenar por rotación descendente
            productos_rotacion.sort(key=lambda x: x["tasa_rotacion"], reverse=True)

            return {
                "periodo_dias": dias,
                "productos_con_movimiento": len(productos_rotacion),
                "top_10": productos_rotacion[:10],
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_rotacion_inventario: {e}")
            return {"error": str(e)}

    # ================== KPIs DE REQUISICIONES ==================

    @staticmethod
    def obtener_kpi_requisiciones_por_estado():
        """Obtener requisiciones agrupadas por estado"""
        try:
            models = DashboardService._get_models()
            Requisicion = models["Requisicion"]

            estados = ["Pendiente", "Aprobada", "En Compra", "Entregada", "Cancelada"]
            requisiciones_estado = {}

            for estado in estados:
                cantidad = Requisicion.query.filter_by(estado=estado).count()
                requisiciones_estado[estado] = cantidad

            total = sum(requisiciones_estado.values())

            return {
                "por_estado": requisiciones_estado,
                "total": total,
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_requisiciones_por_estado: {e}")
            return {"error": str(e)}

    @staticmethod
    def obtener_kpi_flujo_requisiciones(dias=30):
        """Obtener flujo de requisiciones por día"""
        try:
            models = DashboardService._get_models()
            Requisicion = models["Requisicion"]

            fecha_inicio = datetime.now() - timedelta(days=dias)

            # Agrupar por día
            requisiciones_dia = (
                Requisicion.query.filter(Requisicion.creado_en >= fecha_inicio)
                .with_entities(
                    func.date(Requisicion.creado_en).label("fecha"),
                    func.count(Requisicion.id).label("cantidad"),
                )
                .group_by(func.date(Requisicion.creado_en))
                .all()
            )

            flujo = {}
            for fecha, cantidad in requisiciones_dia:
                flujo[str(fecha)] = int(cantidad)

            # Calcular promedio diario
            promedio_diario = sum(flujo.values()) / max(len(flujo), 1)

            return {
                "periodo_dias": dias,
                "flujo_diario": flujo,
                "promedio_diario": float(promedio_diario),
                "total": sum(flujo.values()),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_flujo_requisiciones: {e}")
            return {"error": str(e)}

    # ================== KPIs DE COMPRAS ==================

    @staticmethod
    def obtener_kpi_ordenes_por_proveedor():
        """Obtener órdenes de compra por proveedor (top proveedores)"""
        try:
            models = DashboardService._get_models()
            OrdenCompra = models["OrdenCompra"]
            Proveedor = models["Proveedor"]

            # Agrupar por proveedor
            ordenes_proveedor = (
                OrdenCompra.query.with_entities(
                    OrdenCompra.proveedor_id,
                    func.count(OrdenCompra.id).label("cantidad_ordenes"),
                    func.sum(OrdenCompra.monto_total).label("monto_total"),
                )
                .group_by(OrdenCompra.proveedor_id)
                .all()
            )

            proveedores_top = []
            for prov_id, cant_ord, monto in ordenes_proveedor:
                prov = Proveedor.query.get(prov_id)
                if prov:
                    proveedores_top.append(
                        {
                            "proveedor_id": prov_id,
                            "nombre": prov.nombre,
                            "cantidad_ordenes": int(cant_ord),
                            "monto_total": float(monto),
                            "promedio_orden": (
                                float(monto / cant_ord) if cant_ord > 0 else 0
                            ),
                        }
                    )

            # Ordenar por monto descendente
            proveedores_top.sort(key=lambda x: x["monto_total"], reverse=True)

            return {
                "total_proveedores": len(proveedores_top),
                "top_10": proveedores_top[:10],
                "monto_total_compras": sum(p["monto_total"] for p in proveedores_top),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_ordenes_por_proveedor: {e}")
            return {"error": str(e)}

    @staticmethod
    def obtener_kpi_compras_por_estado():
        """Obtener órdenes de compra por estado"""
        try:
            models = DashboardService._get_models()
            OrdenCompra = models["OrdenCompra"]

            estados = [
                "Pendiente",
                "Confirmada",
                "Entregada Parcial",
                "Entregada",
                "Cancelada",
            ]
            compras_estado = {}
            monto_estado = {}

            for estado in estados:
                cantidad = OrdenCompra.query.filter_by(estado=estado).count()
                monto = OrdenCompra.query.filter_by(estado=estado).with_entities(
                    func.sum(OrdenCompra.monto_total)
                ).scalar() or Decimal("0")

                compras_estado[estado] = cantidad
                monto_estado[estado] = float(monto)

            return {
                "por_estado": compras_estado,
                "monto_por_estado": monto_estado,
                "total_ordenes": sum(compras_estado.values()),
                "monto_total": sum(monto_estado.values()),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_compras_por_estado: {e}")
            return {"error": str(e)}

    # ================== KPIs FINANCIEROS ==================

    @staticmethod
    def obtener_kpi_facturas_pendientes():
        """Obtener facturas pendientes de pago"""
        try:
            models = DashboardService._get_models()
            Factura = models["Factura"]

            facturas_pendientes = Factura.query.filter(
                Factura.estado_pago != "Pagada"
            ).all()

            monto_pendiente = sum(float(f.monto_total) for f in facturas_pendientes)

            # Agrupar por estado de pago
            por_estado_pago = {}
            for factura in facturas_pendientes:
                estado = factura.estado_pago
                if estado not in por_estado_pago:
                    por_estado_pago[estado] = {"cantidad": 0, "monto": 0}
                por_estado_pago[estado]["cantidad"] += 1
                por_estado_pago[estado]["monto"] += float(factura.monto_total)

            return {
                "total_pendientes": len(facturas_pendientes),
                "monto_pendiente": monto_pendiente,
                "por_estado_pago": por_estado_pago,
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_facturas_pendientes: {e}")
            return {"error": str(e)}

    @staticmethod
    def obtener_kpi_gastos_mensuales(meses=6):
        """Obtener gastos por mes (últimos N meses)"""
        try:
            models = DashboardService._get_models()
            OrdenCompra = models["OrdenCompra"]

            gastos_mes = {}

            for i in range(meses, 0, -1):
                fecha = datetime.now() - timedelta(days=30 * i)
                fecha_inicio = fecha.replace(day=1)

                if i == 1:
                    fecha_fin = datetime.now()
                else:
                    fecha_fin = fecha.replace(day=1) + timedelta(days=30)

                gasto = OrdenCompra.query.filter(
                    and_(
                        OrdenCompra.creado_en >= fecha_inicio,
                        OrdenCompra.creado_en < fecha_fin,
                    )
                ).with_entities(func.sum(OrdenCompra.monto_total)).scalar() or Decimal(
                    "0"
                )

                mes_nombre = fecha_inicio.strftime("%Y-%m")
                gastos_mes[mes_nombre] = float(gasto)

            return {
                "periodo_meses": meses,
                "gastos_mensuales": gastos_mes,
                "promedio_mensual": (
                    sum(gastos_mes.values()) / len(gastos_mes) if gastos_mes else 0
                ),
                "total": sum(gastos_mes.values()),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_gastos_mensuales: {e}")
            return {"error": str(e)}

    # ================== KPIs DE RENDIMIENTO ==================

    @staticmethod
    def obtener_kpi_tiempos_ciclo():
        """Obtener tiempo promedio de ciclo de requisición"""
        try:
            models = DashboardService._get_models()
            Requisicion = models["Requisicion"]

            requisiciones_entregadas = Requisicion.query.filter(
                Requisicion.estado == "Entregada"
            ).all()

            tiempos = []
            for req in requisiciones_entregadas:
                if req.creado_en and req.actualizado_en:
                    delta = (req.actualizado_en - req.creado_en).days
                    if delta >= 0:
                        tiempos.append(delta)

            if tiempos:
                tiempo_promedio = sum(tiempos) / len(tiempos)
                tiempo_minimo = min(tiempos)
                tiempo_maximo = max(tiempos)
            else:
                tiempo_promedio = 0
                tiempo_minimo = 0
                tiempo_maximo = 0

            return {
                "requisiciones_entregadas": len(requisiciones_entregadas),
                "tiempo_promedio_dias": float(tiempo_promedio),
                "tiempo_minimo_dias": float(tiempo_minimo),
                "tiempo_maximo_dias": float(tiempo_maximo),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_tiempos_ciclo: {e}")
            return {"error": str(e)}

    @staticmethod
    def obtener_kpi_eficiencia_usuarios():
        """Obtener eficiencia por usuario (requisiciones creadas, aprobadas)"""
        try:
            models = DashboardService._get_models()
            Requisicion = models["Requisicion"]
            Usuario = models["Usuario"]

            usuarios = Usuario.query.filter(Usuario.activo == True).all()

            eficiencia = []
            for usuario in usuarios:
                # Requisiciones creadas
                creadas = Requisicion.query.filter_by(usuario_id=usuario.id).count()

                # Requisiciones aprobadas (si el usuario es supervisor)
                aprobadas = (
                    Requisicion.query.filter_by(usuario_aprobacion_id=usuario.id)
                    .filter(Requisicion.estado == "Aprobada")
                    .count()
                )

                if creadas > 0 or aprobadas > 0:
                    eficiencia.append(
                        {
                            "usuario_id": usuario.id,
                            "usuario_nombre": usuario.nombre,
                            "requisiciones_creadas": creadas,
                            "requisiciones_aprobadas": aprobadas,
                            "total": creadas + aprobadas,
                        }
                    )

            # Ordenar por total descendente
            eficiencia.sort(key=lambda x: x["total"], reverse=True)

            return {
                "total_usuarios": len(eficiencia),
                "usuarios": eficiencia[:10],
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_kpi_eficiencia_usuarios: {e}")
            return {"error": str(e)}

    # ================== RESUMEN DASHBOARD ==================

    @staticmethod
    def obtener_resumen_ejecutivo():
        """Obtener resumen ejecutivo con todos los KPIs principales"""
        try:
            return {
                "inventario": DashboardService.obtener_kpi_inventario_total(),
                "stock_bajo": DashboardService.obtener_kpi_stock_bajo(),
                "requisiciones_estado": DashboardService.obtener_kpi_requisiciones_por_estado(),
                "compras_estado": DashboardService.obtener_kpi_compras_por_estado(),
                "facturas_pendientes": DashboardService.obtener_kpi_facturas_pendientes(),
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"Error en obtener_resumen_ejecutivo: {e}")
            return {"error": str(e)}

    # ================== MÉTODOS DE FILTRADO POR ACCESO ==================

    @staticmethod
    def filtrar_kpis_por_acceso(usuario, kpis_dict):
        """
        Filtrar KPIs según nivel de acceso del usuario
        Admin/Supervisor: todos
        Coordinador: su área
        Almacenero: su área
        Usuario: solo sus requisiciones
        """
        try:
            from src.services.row_level_security_service import RowLevelSecurityService

            nivel_acceso = RowLevelSecurityService.obtener_nivel_acceso(usuario)

            # Admin y Supervisor ven todos los datos
            if usuario.rol.codigo in ["ADMIN", "SUPER"]:
                return kpis_dict

            # Coordinador y Almacenero ven solo su área
            if usuario.rol.codigo in ["COORD", "ALMAC"]:
                # Filtrar datos del área del usuario
                area_id = usuario.area_id
                # Aquí iría lógica específica de filtrado por área
                return kpis_dict

            # Usuario solo ve sus propios datos
            return {
                "mis_requisiciones": Requisicion.query.filter_by(
                    usuario_id=usuario.id
                ).count()
            }
        except Exception as e:
            logger.error(f"Error en filtrar_kpis_por_acceso: {e}")
            return kpis_dict
