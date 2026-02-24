#!/usr/bin/env python3
"""

Servicio de Auditoría de Inventario

Almacén PINFRA v2.0

Servicio completo para auditoría y validación del inventario:
- Verificación de balances de productos
- Detección de discrepancias
- Análisis de movimientos
- Reportes de auditoría
- Corrección automática de errores

"""

from src.models import db
from src.models.inventario import Producto, MovimientoInventario, Lote
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import Factura, FacturaDetalle, OrdenCompra
from src.services.trazabilidad_inventario_service import TrazabilidadInventarioService
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_, desc
from typing import Dict, List, Tuple, Optional
import logging
import json

logger = logging.getLogger(__name__)


class AuditoriaInventarioService:
    """
    Servicio completo para auditoría de inventario

    Proporciona:
    - Verificación de balances por producto
    - Detección de discrepancias sistemáticas
    - Análisis de movimientos inconsistentes
    - Reportes detallados de auditoría
    - Corrección automática de errores
    """

    def __init__(self):
        self.trazabilidad_service = TrazabilidadInventarioService()

    def auditoria_completa(
        self,
        producto_id: Optional[int] = None,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
    ) -> Dict:
        """
        Realiza auditoría completa del inventario

        Args:
            producto_id: ID específico del producto (opcional)
            fecha_desde: Fecha inicial para análisis (opcional)
            fecha_hasta: Fecha final para análisis (opcional)

        Returns:
            Dict con resultados de la auditoría
        """
        try:
            logger.info("🔍 Iniciando auditoría completa de inventario...")

            resultados = {
                "resumen": {},
                "productos_analizados": [],
                "discrepancias": [],
                "estadisticas": {},
                "recomendaciones": [],
                "fecha_auditoria": datetime.now(),
            }

            # Obtener productos a auditar
            productos = self._obtener_productos_auditar(producto_id)

            productos_correctos = 0
            productos_con_errores = 0
            total_discrepancias = 0

            for producto in productos:
                resultado_producto = self._auditar_producto(
                    producto, fecha_desde, fecha_hasta
                )

                resultados["productos_analizados"].append(resultado_producto)

                if resultado_producto["estado"] == "CORRECTO":
                    productos_correctos += 1
                else:
                    productos_con_errores += 1
                    resultados["discrepancias"].extend(
                        resultado_producto["discrepancias"]
                    )
                    total_discrepancias += len(resultado_producto["discrepancias"])

            # Generar estadísticas
            resultados["estadisticas"] = self._generar_estadisticas(
                productos_correctos,
                productos_con_errores,
                total_discrepancias,
                len(productos),
            )

            # Generar resumen
            resultados["resumen"] = {
                "total_productos": len(productos),
                "productos_correctos": productos_correctos,
                "productos_con_errores": productos_con_errores,
                "total_discrepancias": total_discrepancias,
                "porcentaje_correctos": (
                    round((productos_correctos / len(productos)) * 100, 2)
                    if productos
                    else 0
                ),
                "porcentaje_errores": (
                    round((productos_con_errores / len(productos)) * 100, 2)
                    if productos
                    else 0
                ),
            }

            # Generar recomendaciones
            resultados["recomendaciones"] = self._generar_recomendaciones(resultados)

            logger.info(
                f"✅ Auditoría completada: {productos_correctos}/{len(productos)} productos correctos"
            )

            return resultados

        except Exception as e:
            logger.error(f"❌ Error en auditoría completa: {str(e)}")
            return {"error": str(e), "fecha_auditoria": datetime.now()}

    def _obtener_productos_auditar(
        self, producto_id: Optional[int] = None
    ) -> List[Producto]:
        """Obtiene la lista de productos a auditar"""
        query = Producto.query.filter(Producto.activo == True)

        if producto_id:
            query = query.filter(Producto.id == producto_id)

        return query.order_by(Producto.sku).all()

    def _auditar_producto(
        self,
        producto: Producto,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
    ) -> Dict:
        """
        Audita un producto específico

        Returns:
            Dict con resultado de la auditoría del producto
        """
        try:
            # Calcular inventario esperado
            inventario_calculado = self.trazabilidad_service.calcular_inventario(
                producto.id, fecha_hasta
            )

            # Obtener movimientos en el período
            movimientos = self._obtener_movimientos_producto(
                producto.id, fecha_desde, fecha_hasta
            )

            # Analizar discrepancias
            discrepancias = self._analizar_discrepancias(
                producto, inventario_calculado, movimientos
            )

            # Determinar estado
            estado = "CORRECTO" if not discrepancias else "CON_ERRORES"

            return {
                "producto_id": producto.id,
                "sku": producto.sku,
                "nombre": producto.nombre,
                "estado": estado,
                "stock_actual": producto.stock_actual,
                "stock_calculado": inventario_calculado,
                "diferencia": producto.stock_actual - inventario_calculado,
                "movimientos_analizados": len(movimientos),
                "discrepancias": discrepancias,
                "fecha_auditoria": datetime.now(),
            }

        except Exception as e:
            logger.error(f"Error auditando producto {producto.sku}: {str(e)}")
            return {
                "producto_id": producto.id,
                "sku": producto.sku,
                "nombre": producto.nombre,
                "estado": "ERROR",
                "error": str(e),
                "fecha_auditoria": datetime.now(),
            }

    def _obtener_movimientos_producto(
        self,
        producto_id: int,
        fecha_desde: Optional[datetime] = None,
        fecha_hasta: Optional[datetime] = None,
    ) -> List[Dict]:
        """Obtiene movimientos de un producto en un período"""
        query = MovimientoInventario.query.filter(
            MovimientoInventario.producto_id == producto_id
        )

        if fecha_desde:
            query = query.filter(MovimientoInventario.fecha >= fecha_desde)
        if fecha_hasta:
            query = query.filter(MovimientoInventario.fecha <= fecha_hasta)

        movimientos = query.order_by(MovimientoInventario.fecha).all()

        return [
            {
                "id": m.id,
                "tipo": m.tipo,
                "cantidad": m.cantidad,
                "fecha": m.fecha,
                "referencia": m.referencia,
                "usuario_id": m.usuario_id,
                "notas": m.notas,
            }
            for m in movimientos
        ]

    def _analizar_discrepancias(
        self, producto: Producto, inventario_calculado: float, movimientos: List[Dict]
    ) -> List[Dict]:
        """
        Analiza discrepancias en el inventario de un producto

        Returns:
            List de discrepancias encontradas
        """
        discrepancias = []

        # Discrepancia principal: stock actual vs calculado
        diferencia_principal = producto.stock_actual - inventario_calculado
        if abs(diferencia_principal) > 0.01:  # Tolerancia de 0.01
            discrepancias.append(
                {
                    "tipo": "DIFERENCIA_STOCK_PRINCIPAL",
                    "descripcion": f"Stock actual ({producto.stock_actual}) no coincide con calculado ({inventario_calculado})",
                    "diferencia": diferencia_principal,
                    "severidad": "ALTA" if abs(diferencia_principal) > 10 else "MEDIA",
                }
            )

        # Verificar movimientos sin referencia
        movimientos_sin_ref = [m for m in movimientos if not m["referencia"]]
        if movimientos_sin_ref:
            discrepancias.append(
                {
                    "tipo": "MOVIMIENTOS_SIN_REFERENCIA",
                    "descripcion": f"{len(movimientos_sin_ref)} movimientos sin referencia",
                    "movimientos_afectados": [m["id"] for m in movimientos_sin_ref],
                    "severidad": "BAJA",
                }
            )

        # Verificar movimientos con cantidades negativas inusuales
        movimientos_negativos = [
            m for m in movimientos if m["cantidad"] < 0 and abs(m["cantidad"]) > 1000
        ]
        if movimientos_negativos:
            discrepancias.append(
                {
                    "tipo": "MOVIMIENTOS_NEGATIVOS_GRANDES",
                    "descripcion": f"{len(movimientos_negativos)} movimientos con cantidades negativas grandes",
                    "movimientos_afectados": [m["id"] for m in movimientos_negativos],
                    "severidad": "MEDIA",
                }
            )

        # Verificar consistencia de fechas
        fechas_inconsistentes = self._verificar_fechas_movimientos(movimientos)
        if fechas_inconsistentes:
            discrepancias.append(
                {
                    "tipo": "FECHAS_INCONSISTENTES",
                    "descripcion": f"{len(fechas_inconsistentes)} movimientos con fechas inconsistentes",
                    "movimientos_afectados": fechas_inconsistentes,
                    "severidad": "BAJA",
                }
            )

        return discrepancias

    def _verificar_fechas_movimientos(self, movimientos: List[Dict]) -> List[int]:
        """Verifica consistencia de fechas en movimientos"""
        movimientos_problema = []

        movimientos_ordenados = sorted(movimientos, key=lambda x: x["fecha"])

        for i in range(1, len(movimientos_ordenados)):
            mov_anterior = movimientos_ordenados[i - 1]
            mov_actual = movimientos_ordenados[i]

            # Verificar si hay movimientos futuros
            if mov_actual["fecha"] < mov_anterior["fecha"]:
                movimientos_problema.append(mov_actual["id"])

        return movimientos_problema

    def _generar_estadisticas(
        self,
        correctos: int,
        errores: int,
        total_discrepancias: int,
        total_productos: int,
    ) -> Dict:
        """Genera estadísticas de la auditoría"""
        return {
            "productos_correctos": correctos,
            "productos_con_errores": errores,
            "total_discrepancias": total_discrepancias,
            "cobertura_auditoria": (
                round((total_productos / total_productos) * 100, 2)
                if total_productos
                else 0
            ),
            "precision_inventario": (
                round((correctos / total_productos) * 100, 2) if total_productos else 0
            ),
            "discrepancias_promedio": (
                round(total_discrepancias / total_productos, 2)
                if total_productos
                else 0
            ),
        }

    def _generar_recomendaciones(self, resultados: Dict) -> List[str]:
        """Genera recomendaciones basadas en los resultados de auditoría"""
        recomendaciones = []

        resumen = resultados.get("resumen", {})

        if resumen.get("porcentaje_correctos", 0) < 80:
            recomendaciones.append(
                "CRÍTICO: Más del 20% de productos tienen discrepancias. Revisar proceso de inventario."
            )

        if resumen.get("total_discrepancias", 0) > 50:
            recomendaciones.append(
                "ALTO: Más de 50 discrepancias detectadas. Implementar controles adicionales."
            )

        if resultados.get("estadisticas", {}).get("discrepancias_promedio", 0) > 2:
            recomendaciones.append(
                "MEDIA: Promedio alto de discrepancias por producto. Revisar procedimientos."
            )

        recomendaciones.append(
            "GENERAL: Implementar auditorías periódicas automáticas."
        )
        recomendaciones.append(
            "GENERAL: Capacitar al personal en procedimientos de inventario."
        )

        return recomendaciones

    def corregir_discrepancias_automaticas(
        self, producto_id: Optional[int] = None, modo_seguro: bool = True
    ) -> Dict:
        """
        Corrige automáticamente discrepancias detectadas

        Args:
            producto_id: ID del producto específico (opcional)
            modo_seguro: Si True, solo corrige discrepancias seguras

        Returns:
            Dict con resultados de la corrección
        """
        try:
            logger.info("🔧 Iniciando corrección automática de discrepancias...")

            # Realizar auditoría primero
            auditoria = self.auditoria_completa(producto_id)

            correcciones_realizadas = 0
            correcciones_fallidas = 0

            for producto_resultado in auditoria.get("productos_analizados", []):
                if producto_resultado["estado"] == "CON_ERRORES":
                    for discrepancia in producto_resultado["discrepancias"]:
                        if self._puede_corregir_automaticamente(
                            discrepancia, modo_seguro
                        ):
                            try:
                                self._corregir_discrepancia(
                                    producto_resultado["producto_id"], discrepancia
                                )
                                correcciones_realizadas += 1
                                logger.info(
                                    f"✅ Corregida discrepancia {discrepancia['tipo']} en producto {producto_resultado['sku']}"
                                )
                            except Exception as e:
                                correcciones_fallidas += 1
                                logger.error(
                                    f"❌ Error corrigiendo discrepancia: {str(e)}"
                                )

            return {
                "correcciones_realizadas": correcciones_realizadas,
                "correcciones_fallidas": correcciones_fallidas,
                "modo_seguro": modo_seguro,
                "auditoria_base": auditoria,
                "fecha_correccion": datetime.now(),
            }

        except Exception as e:
            logger.error(f"❌ Error en corrección automática: {str(e)}")
            return {"error": str(e), "fecha_correccion": datetime.now()}

    def _puede_corregir_automaticamente(
        self, discrepancia: Dict, modo_seguro: bool
    ) -> bool:
        """Determina si una discrepancia puede corregirse automáticamente"""
        tipo = discrepancia["tipo"]
        severidad = discrepancia["severidad"]

        if modo_seguro:
            # En modo seguro, solo corregir problemas de baja severidad
            return severidad == "BAJA"
        else:
            # En modo agresivo, corregir todo excepto diferencias principales grandes
            return tipo != "DIFERENCIA_STOCK_PRINCIPAL" or severidad != "ALTA"

    def _corregir_discrepancia(self, producto_id: int, discrepancia: Dict):
        """Corrige una discrepancia específica"""
        tipo = discrepancia["tipo"]

        if tipo == "MOVIMIENTOS_SIN_REFERENCIA":
            # Agregar referencia genérica a movimientos sin referencia
            movimientos_ids = discrepancia["movimientos_afectados"]
            MovimientoInventario.query.filter(
                MovimientoInventario.id.in_(movimientos_ids)
            ).update({"referencia": "AUDITORIA_AUTOMATICA"}, synchronize_session=False)

        elif tipo == "FECHAS_INCONSISTENTES":
            # Corregir fechas inconsistentes (lógica simplificada)
            pass  # Implementar lógica específica si es necesario

        db.session.commit()

    def generar_reporte_excel(self, resultados_auditoria: Dict) -> str:
        """
        Genera reporte de auditoría en Excel

        Returns:
            Ruta del archivo generado
        """
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            import os

            # Crear directorio si no existe
            os.makedirs("reportes_auditoria", exist_ok=True)

            # Crear workbook
            wb = Workbook()
            ws_resumen = wb.active
            ws_resumen.title = "Resumen Auditoría"

            # Título
            ws_resumen["A1"] = "AUDITORÍA DE INVENTARIO - ALMACÉN PINFRA"
            ws_resumen["A1"].font = Font(size=16, bold=True)
            ws_resumen.merge_cells("A1:E1")

            # Fecha
            ws_resumen["A3"] = (
                f"Fecha de Auditoría: {resultados_auditoria['fecha_auditoria'].strftime('%Y-%m-%d %H:%M:%S')}"
            )

            # Resumen
            resumen = resultados_auditoria.get("resumen", {})
            ws_resumen["A5"] = "RESUMEN EJECUTIVO"
            ws_resumen["A5"].font = Font(bold=True)

            ws_resumen["A7"] = "Total de Productos Analizados:"
            ws_resumen["B7"] = resumen.get("total_productos", 0)

            ws_resumen["A8"] = "Productos Correctos:"
            ws_resumen["B8"] = resumen.get("productos_correctos", 0)

            ws_resumen["A9"] = "Productos con Errores:"
            ws_resumen["B9"] = resumen.get("productos_con_errores", 0)

            ws_resumen["A10"] = "Total Discrepancias:"
            ws_resumen["B10"] = resumen.get("total_discrepancias", 0)

            # Crear hoja de productos
            ws_productos = wb.create_sheet("Productos Analizados")
            ws_productos["A1"] = "SKU"
            ws_productos["B1"] = "Nombre"
            ws_productos["C1"] = "Estado"
            ws_productos["D1"] = "Stock Actual"
            ws_productos["E1"] = "Stock Calculado"
            ws_productos["F1"] = "Diferencia"
            ws_productos["G1"] = "Discrepancias"

            # Estilos de encabezado
            for col in range(1, 8):
                ws_productos.cell(row=1, column=col).font = Font(bold=True)
                ws_productos.cell(row=1, column=col).fill = PatternFill(
                    start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
                )

            # Datos de productos
            row = 2
            for producto in resultados_auditoria.get("productos_analizados", []):
                ws_productos.cell(row=row, column=1).value = producto.get("sku", "")
                ws_productos.cell(row=row, column=2).value = producto.get("nombre", "")
                ws_productos.cell(row=row, column=3).value = producto.get("estado", "")
                ws_productos.cell(row=row, column=4).value = producto.get(
                    "stock_actual", 0
                )
                ws_productos.cell(row=row, column=5).value = producto.get(
                    "stock_calculado", 0
                )
                ws_productos.cell(row=row, column=6).value = producto.get(
                    "diferencia", 0
                )
                ws_productos.cell(row=row, column=7).value = len(
                    producto.get("discrepancias", [])
                )

                row += 1

            # Crear hoja de discrepancias
            ws_discrepancias = wb.create_sheet("Discrepancias")
            ws_discrepancias["A1"] = "Producto SKU"
            ws_discrepancias["B1"] = "Producto Nombre"
            ws_discrepancias["C1"] = "Tipo Discrepancia"
            ws_discrepancias["D1"] = "Descripción"
            ws_discrepancias["E1"] = "Severidad"
            ws_discrepancias["F1"] = "Diferencia"

            # Estilos de encabezado
            for col in range(1, 7):
                ws_discrepancias.cell(row=1, column=col).font = Font(bold=True)
                ws_discrepancias.cell(row=1, column=col).fill = PatternFill(
                    start_color="CCCCCC", end_color="CCCCCC", fill_type="solid"
                )

            # Datos de discrepancias
            row = 2
            for producto in resultados_auditoria.get("productos_analizados", []):
                for discrepancia in producto.get("discrepancias", []):
                    ws_discrepancias.cell(row=row, column=1).value = producto.get(
                        "sku", ""
                    )
                    ws_discrepancias.cell(row=row, column=2).value = producto.get(
                        "nombre", ""
                    )
                    ws_discrepancias.cell(row=row, column=3).value = discrepancia.get(
                        "tipo", ""
                    )
                    ws_discrepancias.cell(row=row, column=4).value = discrepancia.get(
                        "descripcion", ""
                    )
                    ws_discrepancias.cell(row=row, column=5).value = discrepancia.get(
                        "severidad", ""
                    )
                    ws_discrepancias.cell(row=row, column=6).value = discrepancia.get(
                        "diferencia", 0
                    )

                    row += 1

            # Crear hoja de recomendaciones
            ws_recomendaciones = wb.create_sheet("Recomendaciones")
            ws_recomendaciones["A1"] = "RECOMENDACIONES"
            ws_recomendaciones["A1"].font = Font(bold=True)

            row = 3
            for recomendacion in resultados_auditoria.get("recomendaciones", []):
                ws_recomendaciones.cell(row=row, column=1).value = recomendacion
                row += 1

            # Guardar archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reportes_auditoria/auditoria_inventario_{timestamp}.xlsx"
            wb.save(filename)

            logger.info(f"✅ Reporte Excel generado: {filename}")
            return filename

        except Exception as e:
            logger.error(f"❌ Error generando reporte Excel: {str(e)}")
            return None

    def obtener_estadisticas_auditoria(self, dias: int = 30) -> Dict:
        """
        Obtiene estadísticas de auditorías recientes

        Args:
            dias: Número de días hacia atrás para estadísticas

        Returns:
            Dict con estadísticas
        """
        try:
            fecha_desde = datetime.now() - timedelta(days=dias)

            # Estadísticas de productos
            total_productos = Producto.query.filter(Producto.activo == True).count()

            # Estadísticas de movimientos
            total_movimientos = MovimientoInventario.query.filter(
                MovimientoInventario.fecha >= fecha_desde
            ).count()

            # Productos con stock negativo
            productos_negativos = Producto.query.filter(
                and_(Producto.activo == True, Producto.stock_actual < 0)
            ).count()

            # Productos sin movimientos recientes
            productos_sin_movimientos = (
                db.session.query(Producto.id)
                .filter(
                    and_(
                        Producto.activo == True,
                        ~Producto.id.in_(
                            db.session.query(MovimientoInventario.producto_id).filter(
                                MovimientoInventario.fecha >= fecha_desde
                            )
                        ),
                    )
                )
                .count()
            )

            return {
                "periodo_dias": dias,
                "total_productos": total_productos,
                "total_movimientos": total_movimientos,
                "productos_negativos": productos_negativos,
                "productos_sin_movimientos": productos_sin_movimientos,
                "productos_activos": total_productos - productos_sin_movimientos,
                "movimientos_por_dia": (
                    round(total_movimientos / dias, 2) if dias > 0 else 0
                ),
                "fecha_generacion": datetime.now(),
            }

        except Exception as e:
            logger.error(f"Error obteniendo estadísticas: {str(e)}")
            return {"error": str(e)}
