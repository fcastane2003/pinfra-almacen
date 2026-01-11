"""
Prediction Service - TASK 10
Sistema de Gestión de Almacén PINFRA v2.0

Servicio de predicción de demanda e inteligencia de inventario
Análisis de tendencias, forecasting y recomendaciones automáticas
"""

from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import and_, func
import logging
import statistics
import math

logger = logging.getLogger(__name__)


class PredictionService:
    """
    Servicio para predicción de demanda e inteligencia de inventario

    Características:
    - Análisis de tendencias históricas
    - Forecasting simple (media móvil, tendencia lineal)
    - Cálculo automático de puntos de reorden
    - Alertas inteligentes de stock
    - Recomendaciones de compra
    - Análisis de patrones estacionales
    """

    @staticmethod
    def _get_models():
        """Obtener modelos dinámicamente"""
        from src.models import (
            Requisicion,
            OrdenCompra,
            Producto,
            MovimientoInventario,
            db,
        )

        return {
            "Requisicion": Requisicion,
            "OrdenCompra": OrdenCompra,
            "Producto": Producto,
            "MovimientoInventario": MovimientoInventario,
            "db": db,
        }

    # ================== ANÁLISIS DE TENDENCIAS ==================

    @staticmethod
    def obtener_historial_movimientos(producto_id, dias=90):
        """
        Obtener historial de movimientos de un producto

        Args:
            producto_id: ID del producto
            dias: Período de análisis en días

        Returns:
            Lista de movimientos con fechas
        """
        try:
            models = PredictionService._get_models()
            MovimientoInventario = models["MovimientoInventario"]

            fecha_inicio = datetime.now() - timedelta(days=dias)

            movimientos = MovimientoInventario.query.filter(
                and_(
                    MovimientoInventario.producto_id == producto_id,
                    MovimientoInventario.creado_en >= fecha_inicio,
                )
            ).all()

            historial = []
            for mov in movimientos:
                historial.append(
                    {
                        "fecha": mov.creado_en.date().isoformat(),
                        "tipo": mov.tipo,
                        "cantidad": float(mov.cantidad),
                        "saldo_anterior": (
                            float(mov.saldo_anterior)
                            if hasattr(mov, "saldo_anterior")
                            else 0
                        ),
                    }
                )

            return historial

        except Exception as e:
            logger.error(f"Error en obtener_historial_movimientos: {e}")
            return []

    @staticmethod
    def obtener_promedio_diario(producto_id, dias=30):
        """
        Obtener promedio de consumo/movimiento diario

        Args:
            producto_id: ID del producto
            dias: Período de análisis

        Returns:
            Promedio diario de cantidad
        """
        try:
            models = PredictionService._get_models()
            MovimientoInventario = models["MovimientoInventario"]

            fecha_inicio = datetime.now() - timedelta(days=dias)

            movimientos = MovimientoInventario.query.filter(
                and_(
                    MovimientoInventario.producto_id == producto_id,
                    MovimientoInventario.tipo == "salida",
                    MovimientoInventario.creado_en >= fecha_inicio,
                )
            ).all()

            if not movimientos:
                return 0

            total_cantidad = sum(float(m.cantidad) for m in movimientos)
            promedio_diario = total_cantidad / dias

            return round(promedio_diario, 2)

        except Exception as e:
            logger.error(f"Error en obtener_promedio_diario: {e}")
            return 0

    # ================== FORECASTING (PREDICCIÓN) ==================

    @staticmethod
    def prediccion_media_movil(producto_id, periodos_futuros=7, dias_historico=30):
        """
        Predicción usando media móvil simple

        Args:
            producto_id: ID del producto
            periodos_futuros: Días a predecir
            dias_historico: Datos históricos a usar

        Returns:
            Predicción con valores diarios
        """
        try:
            historial = PredictionService.obtener_historial_movimientos(
                producto_id, dias_historico
            )

            if not historial:
                return {"prediccion": [], "confianza": 0}

            # Agrupar por día y calcular salidas
            consumo_diario = {}
            for mov in historial:
                fecha = mov["fecha"]
                if mov["tipo"] == "salida":
                    if fecha not in consumo_diario:
                        consumo_diario[fecha] = 0
                    consumo_diario[fecha] += mov["cantidad"]

            # Ordenar fechas
            fechas_ordenadas = sorted(consumo_diario.keys())
            cantidades = [consumo_diario[f] for f in fechas_ordenadas]

            if not cantidades:
                return {"prediccion": [], "confianza": 0}

            # Calcular media móvil (últimos 7 días)
            ventana = min(7, len(cantidades))
            promedio = statistics.mean(cantidades[-ventana:])

            # Generar predicción
            prediccion = []
            fecha_actual = datetime.now()

            for i in range(periodos_futuros):
                fecha_pred = (fecha_actual + timedelta(days=i + 1)).date()
                prediccion.append(
                    {
                        "fecha": fecha_pred.isoformat(),
                        "cantidad_predicha": round(promedio, 2),
                        "metodo": "media_movil",
                        "confianza": 0.85,
                    }
                )

            return {
                "prediccion": prediccion,
                "promedio_historico": round(promedio, 2),
                "confianza": 0.85,
            }

        except Exception as e:
            logger.error(f"Error en prediccion_media_movil: {e}")
            return {"prediccion": [], "confianza": 0}

    @staticmethod
    def prediccion_tendencia_lineal(producto_id, periodos_futuros=7, dias_historico=30):
        """
        Predicción usando tendencia lineal (regresión simple)

        Args:
            producto_id: ID del producto
            periodos_futuros: Días a predecir
            dias_historico: Datos históricos

        Returns:
            Predicción con tendencia
        """
        try:
            historial = PredictionService.obtener_historial_movimientos(
                producto_id, dias_historico
            )

            if not historial:
                return {"prediccion": [], "confianza": 0}

            # Agrupar por día
            consumo_diario = {}
            for mov in historial:
                fecha = mov["fecha"]
                if mov["tipo"] == "salida":
                    if fecha not in consumo_diario:
                        consumo_diario[fecha] = 0
                    consumo_diario[fecha] += mov["cantidad"]

            fechas_ordenadas = sorted(consumo_diario.keys())
            cantidades = [consumo_diario[f] for f in fechas_ordenadas]

            if len(cantidades) < 2:
                return {"prediccion": [], "confianza": 0}

            # Regresión lineal simple: y = a + bx
            n = len(cantidades)
            x = list(range(n))
            y = cantidades

            x_mean = statistics.mean(x)
            y_mean = statistics.mean(y)

            numerador = sum((x[i] - x_mean) * (y[i] - y_mean) for i in range(n))
            denominador = sum((x[i] - x_mean) ** 2 for i in range(n))

            if denominador == 0:
                return {"prediccion": [], "confianza": 0}

            b = numerador / denominador  # pendiente
            a = y_mean - b * x_mean  # intersección

            # Calcular R² para confianza
            y_pred = [a + b * xi for xi in x]
            ss_res = sum((y[i] - y_pred[i]) ** 2 for i in range(n))
            ss_tot = sum((y[i] - y_mean) ** 2 for i in range(n))
            r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
            confianza = max(0, min(1, r_squared))

            # Predicción
            prediccion = []
            fecha_actual = datetime.now()

            for i in range(periodos_futuros):
                x_pred = n + i
                y_pred = max(0, a + b * x_pred)  # No permitir negativos
                fecha_pred = (fecha_actual + timedelta(days=i + 1)).date()

                prediccion.append(
                    {
                        "fecha": fecha_pred.isoformat(),
                        "cantidad_predicha": round(y_pred, 2),
                        "metodo": "tendencia_lineal",
                        "confianza": round(confianza, 2),
                    }
                )

            return {
                "prediccion": prediccion,
                "promedio_historico": round(y_mean, 2),
                "pendiente": round(b, 3),
                "confianza": round(confianza, 2),
            }

        except Exception as e:
            logger.error(f"Error en prediccion_tendencia_lineal: {e}")
            return {"prediccion": [], "confianza": 0}

    # ================== PUNTOS DE REORDEN ==================

    @staticmethod
    def calcular_punto_reorden(producto_id, dias_entrega=7):
        """
        Calcular punto de reorden (ROP: Reorder Point)

        ROP = (Consumo diario promedio × Días de entrega) + Stock de seguridad

        Args:
            producto_id: ID del producto
            dias_entrega: Días de entrega del proveedor

        Returns:
            Punto de reorden recomendado
        """
        try:
            models = PredictionService._get_models()
            Producto = models["Producto"]

            producto = Producto.query.get(producto_id)
            if not producto:
                return {"error": "Producto no encontrado"}

            # Consumo diario promedio (últimos 30 días)
            consumo_diario = PredictionService.obtener_promedio_diario(
                producto_id, dias=30
            )

            # Stock de seguridad: desviación estándar del consumo
            historial = PredictionService.obtener_historial_movimientos(
                producto_id, dias=30
            )

            if not historial:
                consumo_diario = float(producto.stock_minimo) / 30
                stock_seguridad = consumo_diario * 7
            else:
                consumo_diario = consumo_diario or float(producto.stock_minimo) / 30
                consumos = [m["cantidad"] for m in historial if m["tipo"] == "salida"]

                if len(consumos) > 1:
                    desv_std = statistics.stdev(consumos)
                    stock_seguridad = desv_std * 1.65  # Factor de 95% confianza
                else:
                    stock_seguridad = consumo_diario * 7

            # ROP = (Consumo diario × Días de entrega) + Stock de seguridad
            punto_reorden = (consumo_diario * dias_entrega) + stock_seguridad

            return {
                "producto_id": producto_id,
                "punto_reorden": round(punto_reorden, 2),
                "consumo_diario": round(consumo_diario, 2),
                "stock_seguridad": round(stock_seguridad, 2),
                "dias_entrega": dias_entrega,
                "stock_actual": (
                    float(producto.cantidad_actual)
                    if hasattr(producto, "cantidad_actual")
                    else float(producto.stock_actual)
                ),
                "recomendacion": (
                    "Comprar ahora"
                    if float(producto.stock_actual) < punto_reorden
                    else "OK"
                ),
            }

        except Exception as e:
            logger.error(f"Error en calcular_punto_reorden: {e}")
            return {"error": str(e)}

    # ================== CANTIDAD ECONÓMICA DE ORDEN (EOQ) ==================

    @staticmethod
    def calcular_cantidad_economica_orden(producto_id, costo_mantenimiento=0.25):
        """
        Calcular cantidad económica de orden (EOQ: Economic Order Quantity)

        EOQ = √(2 × D × S / H)
        - D: Demanda anual
        - S: Costo de ordenar
        - H: Costo de mantenimiento unitario anual

        Args:
            producto_id: ID del producto
            costo_mantenimiento: Costo anual de mantener una unidad (%)

        Returns:
            Cantidad óptima a ordenar
        """
        try:
            models = PredictionService._get_models()
            Producto = models["Producto"]

            producto = Producto.query.get(producto_id)
            if not producto:
                return {"error": "Producto no encontrado"}

            # Demanda anual
            consumo_diario = PredictionService.obtener_promedio_diario(
                producto_id, dias=30
            )
            demanda_anual = consumo_diario * 365

            if demanda_anual == 0:
                return {"error": "Sin demanda registrada"}

            # Costo de ordenar (estimado)
            costo_orden = 50  # Costo fijo de hacer una orden

            # Costo de mantenimiento unitario anual
            precio_unitario = (
                float(producto.precio_unitario)
                if hasattr(producto, "precio_unitario")
                else float(producto.costo_unitario)
            )
            costo_mant_unitario = precio_unitario * costo_mantenimiento

            if costo_mant_unitario == 0:
                return {"error": "Costo de mantenimiento inválido"}

            # EOQ = √(2 × D × S / H)
            eoq = math.sqrt((2 * demanda_anual * costo_orden) / costo_mant_unitario)

            return {
                "producto_id": producto_id,
                "cantidad_economica_orden": round(eoq, 2),
                "demanda_anual": round(demanda_anual, 2),
                "consumo_diario": round(consumo_diario, 2),
                "costo_orden": costo_orden,
                "costo_mantenimiento_unitario": round(costo_mant_unitario, 2),
                "frecuencia_orden_anual": (
                    round(demanda_anual / eoq, 2) if eoq > 0 else 0
                ),
            }

        except Exception as e:
            logger.error(f"Error en calcular_cantidad_economica_orden: {e}")
            return {"error": str(e)}

    # ================== ANÁLISIS DE ALERTAS ==================

    @staticmethod
    def generar_alertas_inteligentes(producto_id=None):
        """
        Generar alertas inteligentes de stock

        Args:
            producto_id: ID del producto (opcional, si None analiza todos)

        Returns:
            Lista de alertas con severidad
        """
        try:
            models = PredictionService._get_models()
            Producto = models["Producto"]

            query = Producto.query
            if producto_id:
                query = query.filter_by(id=producto_id)

            productos = query.all()
            alertas = []

            for producto in productos:
                stock_actual = (
                    float(producto.cantidad_actual)
                    if hasattr(producto, "cantidad_actual")
                    else float(producto.stock_actual)
                )
                stock_minimo = float(producto.stock_minimo)
                stock_maximo = (
                    float(producto.stock_maximo)
                    if hasattr(producto, "stock_maximo")
                    else stock_minimo * 2
                )

                # Alert 1: Stock crítico
                if stock_actual < (stock_minimo * 0.3):
                    alertas.append(
                        {
                            "producto_id": producto.id,
                            "producto_nombre": producto.nombre,
                            "tipo": "stock_critico",
                            "severidad": "CRÍTICA",
                            "mensaje": f"Stock crítico: {stock_actual} unidades (mínimo: {stock_minimo})",
                            "accion_recomendada": "COMPRAR INMEDIATAMENTE",
                        }
                    )

                # Alert 2: Stock bajo
                elif stock_actual < stock_minimo:
                    alertas.append(
                        {
                            "producto_id": producto.id,
                            "producto_nombre": producto.nombre,
                            "tipo": "stock_bajo",
                            "severidad": "ALTA",
                            "mensaje": f"Stock bajo: {stock_actual} unidades (mínimo: {stock_minimo})",
                            "accion_recomendada": "Crear orden de compra",
                        }
                    )

                # Alert 3: Stock excesivo
                elif stock_actual > stock_maximo:
                    alertas.append(
                        {
                            "producto_id": producto.id,
                            "producto_nombre": producto.nombre,
                            "tipo": "stock_excesivo",
                            "severidad": "MEDIA",
                            "mensaje": f"Stock excesivo: {stock_actual} unidades (máximo: {stock_maximo})",
                            "accion_recomendada": "Reducir compras, revisar demanda",
                        }
                    )

                # Alert 4: Producto lento
                consumo_diario = PredictionService.obtener_promedio_diario(
                    producto.id, dias=90
                )
                if stock_actual > 0 and consumo_diario < 0.1:
                    dias_cobertura = (
                        stock_actual / 0.1 if consumo_diario > 0 else float("inf")
                    )
                    if dias_cobertura > 180:
                        alertas.append(
                            {
                                "producto_id": producto.id,
                                "producto_nombre": producto.nombre,
                                "tipo": "producto_lento",
                                "severidad": "BAJA",
                                "mensaje": f"Producto de lenta rotación: {dias_cobertura:.0f} días de cobertura",
                                "accion_recomendada": "Evaluar descontinuar o promocionar",
                            }
                        )

            return alertas

        except Exception as e:
            logger.error(f"Error en generar_alertas_inteligentes: {e}")
            return []

    # ================== RECOMENDACIONES ==================

    @staticmethod
    def obtener_recomendaciones(producto_id):
        """
        Obtener recomendaciones inteligentes para un producto

        Args:
            producto_id: ID del producto

        Returns:
            Lista de recomendaciones accionables
        """
        try:
            models = PredictionService._get_models()
            Producto = models["Producto"]

            producto = Producto.query.get(producto_id)
            if not producto:
                return {"error": "Producto no encontrado"}

            recomendaciones = []

            # ROP
            rop_data = PredictionService.calcular_punto_reorden(producto_id)
            if "error" not in rop_data and rop_data["recomendacion"] == "Comprar ahora":
                recomendaciones.append(
                    {
                        "tipo": "COMPRA_URGENTE",
                        "descripcion": f"Stock bajo punto de reorden ({rop_data['punto_reorden']} unidades)",
                        "prioridad": "ALTA",
                        "cantidad_sugerida": round(rop_data["punto_reorden"] * 2, 0),
                    }
                )

            # EOQ
            eoq_data = PredictionService.calcular_cantidad_economica_orden(producto_id)
            if "error" not in eoq_data:
                recomendaciones.append(
                    {
                        "tipo": "CANTIDAD_OPTIMA",
                        "descripcion": f"Cantidad económica de orden: {eoq_data['cantidad_economica_orden']} unidades",
                        "prioridad": "MEDIA",
                        "cantidad_sugerida": eoq_data["cantidad_economica_orden"],
                        "frecuencia": f"{eoq_data['frecuencia_orden_anual']:.1f} veces/año",
                    }
                )

            # Predicción
            prediccion = PredictionService.prediccion_media_movil(producto_id)
            if prediccion["prediccion"]:
                consumo_pred = prediccion["prediccion"][0]["cantidad_predicha"]
                recomendaciones.append(
                    {
                        "tipo": "TENDENCIA_PREDICHA",
                        "descripcion": f"Consumo predicho para mañana: {consumo_pred} unidades",
                        "prioridad": "BAJA",
                        "confianza": prediccion["confianza"],
                    }
                )

            return {
                "producto_id": producto_id,
                "nombre_producto": producto.nombre,
                "recomendaciones": recomendaciones,
            }

        except Exception as e:
            logger.error(f"Error en obtener_recomendaciones: {e}")
            return {"error": str(e)}

    # ================== RESUMEN EJECUTIVO ==================

    @staticmethod
    def obtener_resumen_prediccion(limite=10):
        """
        Obtener resumen de predicciones para top productos

        Args:
            limite: Número de productos a analizar

        Returns:
            Resumen con predicciones y alertas
        """
        try:
            models = PredictionService._get_models()
            Producto = models["Producto"]

            # Top productos por cantidad
            productos = Producto.query.limit(limite).all()

            resumen = {
                "fecha_generacion": datetime.now().isoformat(),
                "productos_analizados": len(productos),
                "predicciones": [],
                "alertas_totales": 0,
                "recomendaciones_compra": 0,
            }

            alertas_globales = PredictionService.generar_alertas_inteligentes()
            resumen["alertas_totales"] = len(alertas_globales)

            for producto in productos:
                prediccion = PredictionService.prediccion_media_movil(producto.id)
                rop = PredictionService.calcular_punto_reorden(producto.id)

                if "error" not in rop and rop["recomendacion"] == "Comprar ahora":
                    resumen["recomendaciones_compra"] += 1

                resumen["predicciones"].append(
                    {
                        "producto_id": producto.id,
                        "nombre": producto.nombre,
                        "stock_actual": (
                            float(producto.cantidad_actual)
                            if hasattr(producto, "cantidad_actual")
                            else float(producto.stock_actual)
                        ),
                        "consumo_predicho_7d": (
                            sum(
                                p["cantidad_predicha"]
                                for p in prediccion["prediccion"][:7]
                            )
                            if prediccion["prediccion"]
                            else 0
                        ),
                        "confianza": prediccion["confianza"],
                    }
                )

            return resumen

        except Exception as e:
            logger.error(f"Error en obtener_resumen_prediccion: {e}")
            return {"error": str(e)}
