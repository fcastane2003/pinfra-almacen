"""
Servicio de Reportes PEPS/LIFO/Promedio - Valuación de Inventario

Calcula tres métodos de valuación de inventario para análisis comparativo
"""

from decimal import Decimal
from datetime import datetime
from sqlalchemy import func
from flask import current_app
from src.models.inventario import Lote, Producto
from src.models.reportes import (
    ReporteValuacionInventario,
    HistorialConsumoLote,
    AlertaInventario,
    ConfiguracionAlerta,
)


def get_db():
    """Importación tardía de db para evitar circular imports"""
    from app import db

    return db


class ServicioReportesValuacion:
    """Servicio para generar reportes de valuación PEPS/LIFO/Promedio"""

    @staticmethod
    def calcular_valuacion_peps(producto_id):
        """
        Calcula valuación PEPS: ordena lotes por fecha_entrada ASC
        Los lotes más antiguos se consumen primero
        """
        lotes = (
            Lote.query.filter_by(producto_id=producto_id)
            .filter(Lote.cantidad_disponible > 0)
            .order_by(Lote.fecha_entrada.asc())
            .all()
        )

        valor_total = Decimal(0)
        cantidad_total = Decimal(0)

        for lote in lotes:
            valor_lote = Decimal(str(lote.cantidad_disponible)) * Decimal(
                str(lote.costo_unitario)
            )
            valor_total += valor_lote
            cantidad_total += Decimal(str(lote.cantidad_disponible))

        costo_promedio = (
            valor_total / cantidad_total if cantidad_total > 0 else Decimal(0)
        )

        return {
            "valor_total": float(valor_total),
            "cantidad_total": float(cantidad_total),
            "costo_promedio": float(costo_promedio),
            "metodo": "PEPS",
        }

    @staticmethod
    def calcular_valuacion_lifo(producto_id):
        """
        Calcula valuación LIFO: ordena lotes por fecha_entrada DESC
        Los lotes más nuevos se consumen primero
        """
        lotes = (
            Lote.query.filter_by(producto_id=producto_id)
            .filter(Lote.cantidad_disponible > 0)
            .order_by(Lote.fecha_entrada.desc())
            .all()
        )

        valor_total = Decimal(0)
        cantidad_total = Decimal(0)

        for lote in lotes:
            valor_lote = Decimal(str(lote.cantidad_disponible)) * Decimal(
                str(lote.costo_unitario)
            )
            valor_total += valor_lote
            cantidad_total += Decimal(str(lote.cantidad_disponible))

        costo_promedio = (
            valor_total / cantidad_total if cantidad_total > 0 else Decimal(0)
        )

        return {
            "valor_total": float(valor_total),
            "cantidad_total": float(cantidad_total),
            "costo_promedio": float(costo_promedio),
            "metodo": "LIFO",
        }

    @staticmethod
    def calcular_valuacion_promedio(producto_id):
        """
        Calcula valuación por Promedio Ponderado
        Costo promedio = Valor Total / Cantidad Total de todos los lotes
        """
        lotes = (
            Lote.query.filter_by(producto_id=producto_id)
            .filter(Lote.cantidad_disponible > 0)
            .all()
        )

        valor_total = Decimal(0)
        cantidad_total = Decimal(0)

        for lote in lotes:
            valor_lote = Decimal(str(lote.cantidad_disponible)) * Decimal(
                str(lote.costo_unitario)
            )
            valor_total += valor_lote
            cantidad_total += Decimal(str(lote.cantidad_disponible))

        costo_promedio = (
            valor_total / cantidad_total if cantidad_total > 0 else Decimal(0)
        )

        return {
            "valor_total": float(valor_total),
            "cantidad_total": float(cantidad_total),
            "costo_promedio": float(costo_promedio),
            "metodo": "PROMEDIO_PONDERADO",
        }

    @staticmethod
    def generar_reporte_completo(producto_id):
        """
        Genera reporte completo comparando PEPS, LIFO y Promedio
        """
        peps = ServicioReportesValuacion.calcular_valuacion_peps(producto_id)
        lifo = ServicioReportesValuacion.calcular_valuacion_lifo(producto_id)
        promedio = ServicioReportesValuacion.calcular_valuacion_promedio(producto_id)

        # Crear registro en base de datos
        producto = Producto.query.get(producto_id)
        if not producto:
            return {"error": "Producto no encontrado"}

        reporte = ReporteValuacionInventario(
            producto_id=producto_id,
            valor_peps=Decimal(str(peps["valor_total"])),
            cantidad_peps=Decimal(str(peps["cantidad_total"])),
            costo_promedio_peps=Decimal(str(peps["costo_promedio"])),
            valor_lifo=Decimal(str(lifo["valor_total"])),
            cantidad_lifo=Decimal(str(lifo["cantidad_total"])),
            costo_promedio_lifo=Decimal(str(lifo["costo_promedio"])),
            valor_promedio=Decimal(str(promedio["valor_total"])),
            cantidad_promedio=Decimal(str(promedio["cantidad_total"])),
            costo_promedio_ponderado=Decimal(str(promedio["costo_promedio"])),
            diferencia_peps_lifo=Decimal(
                str(peps["valor_total"] - lifo["valor_total"])
            ),
            diferencia_peps_promedio=Decimal(
                str(peps["valor_total"] - promedio["valor_total"])
            ),
            periodo=datetime.now().strftime("%Y-%m"),
        )

        db = get_db()
        db.session.add(reporte)
        db.session.commit()

        return {
            "producto_id": producto_id,
            "producto_sku": producto.sku,
            "producto_nombre": producto.nombre,
            "peps": peps,
            "lifo": lifo,
            "promedio": promedio,
            "diferencia_peps_lifo": peps["valor_total"] - lifo["valor_total"],
            "diferencia_peps_promedio": peps["valor_total"] - promedio["valor_total"],
            "fecha_reporte": datetime.now().isoformat(),
        }

    @staticmethod
    def obtener_analisis_peps(filtro_producto_id=None):
        """
        Obtiene análisis PEPS/FIFO completo para visualización
        Muestra todos los lotes en orden FIFO con sus valores
        Similar al formato que el usuario mostró
        """
        query = Lote.query.filter(Lote.cantidad_disponible > 0)

        if filtro_producto_id:
            query = query.filter_by(producto_id=filtro_producto_id)

        query = query.order_by(Lote.producto_id, Lote.fecha_entrada.asc())

        lotes = query.all()

        analisis = []
        numero_fila = 1

        for lote in lotes:
            valor_lote = float(lote.cantidad_disponible) * float(lote.costo_unitario)

            analisis.append(
                {
                    "id": numero_fila,
                    "sku": lote.producto.sku,
                    "producto": lote.producto.nombre,
                    "lote": lote.codigo_lote,
                    "fecha_entrada": lote.fecha_entrada.isoformat(),
                    "stock": float(lote.cantidad_disponible),
                    "costo_unitario": float(lote.costo_unitario),
                    "valor_total": valor_lote,
                    "lote_id": lote.id,
                }
            )
            numero_fila += 1

        # Totales
        valor_total_inventario = sum(item["valor_total"] for item in analisis)
        cantidad_total = sum(item["stock"] for item in analisis)

        return {
            "lotes": analisis,
            "resumen": {
                "total_lotes": len(analisis),
                "cantidad_total": cantidad_total,
                "valor_total_inventario": valor_total_inventario,
                "costo_promedio_ponderado": (
                    valor_total_inventario / cantidad_total if cantidad_total > 0 else 0
                ),
            },
        }

    @staticmethod
    def registrar_consumo_historial(
        lote_id,
        producto_id,
        requisicion_id,
        requisicion_detalle_id,
        cantidad_consumida,
        costo_unitario,
        orden_fifo,
        entregado_por_id=None,
    ):
        """
        Registra en el historial de consumo cada vez que un lote se consume
        """
        lote = Lote.query.get(lote_id)
        if not lote:
            return False

        historial = HistorialConsumoLote(
            lote_id=lote_id,
            producto_id=producto_id,
            requisicion_id=requisicion_id,
            requisicion_detalle_id=requisicion_detalle_id,
            cantidad_consumida=Decimal(str(cantidad_consumida)),
            costo_unitario_en_consumo=Decimal(str(costo_unitario)),
            costo_total_consumo=Decimal(str(cantidad_consumida))
            * Decimal(str(costo_unitario)),
            orden_fifo=orden_fifo,
            nombre_lote_snapshot=lote.codigo_lote,
            fecha_entrada_lote=lote.fecha_entrada,
            entregado_por_id=entregado_por_id,
        )

        db = get_db()
        db.session.add(historial)
        db.session.commit()

        return True

    @staticmethod
    def obtener_historial_lote(lote_id):
        """Obtiene todo el historial de consumo de un lote"""
        historial = (
            HistorialConsumoLote.query.filter_by(lote_id=lote_id)
            .order_by(HistorialConsumoLote.fecha_consumo.asc())
            .all()
        )

        resultado = []
        for consumo in historial:
            resultado.append(
                {
                    "fecha_consumo": consumo.fecha_consumo.isoformat(),
                    "requisicion_id": consumo.requisicion_id,
                    "cantidad_consumida": float(consumo.cantidad_consumida),
                    "costo_unitario": float(consumo.costo_unitario_en_consumo),
                    "costo_total": float(consumo.costo_total_consumo),
                    "orden_fifo": consumo.orden_fifo,
                }
            )

        return resultado


class ServicioAlertas:
    """Servicio para generar y gestionar alertas de inventario"""

    @staticmethod
    def verificar_alertas_producto(producto_id):
        """
        Verifica y crea alertas para un producto si es necesario
        """
        config = ConfiguracionAlerta.query.filter_by(producto_id=producto_id).first()

        if not config or not config.alertas_habilitadas:
            return

        producto = Producto.query.get(producto_id)
        lotes = Lote.query.filter_by(producto_id=producto_id).all()

        stock_total = sum(lote.cantidad_disponible for lote in lotes)

        # Verificar stock bajo
        if stock_total > 0 and stock_total <= float(config.stock_minimo_alerta):
            ServicioAlertas._crear_alerta(
                producto_id,
                "stock_bajo",
                f"Stock bajo: {stock_total} unidades",
                f"El producto {producto.nombre} tiene solo {stock_total} unidades en stock",
                stock_total,
                float(config.stock_minimo_alerta),
                severity="MEDIA" if stock_total > 0 else "CRÍTICA",
            )

        # Verificar stock crítico
        if stock_total <= float(config.stock_critico):
            ServicioAlertas._crear_alerta(
                producto_id,
                "stock_critico",
                f"Stock crítico: {stock_total} unidades",
                f"El producto {producto.nombre} ha alcanzado el nivel crítico",
                stock_total,
                float(config.stock_critico),
                severity="CRÍTICA",
            )

        # Verificar vencimiento de lotes
        dias_anticipacion = config.dias_anticipacion_vencimiento or 30
        for lote in lotes:
            if lote.fecha_vencimiento:
                dias_para_vencer = (lote.fecha_vencimiento - datetime.now().date()).days
                if 0 <= dias_para_vencer <= dias_anticipacion:
                    ServicioAlertas._crear_alerta(
                        producto_id,
                        "vencimiento_proximo",
                        f"Lote {lote.codigo_lote} próximo a vencer",
                        f"El lote {lote.codigo_lote} vence en {dias_para_vencer} días",
                        float(lote.cantidad_disponible),
                        None,
                        lote_id=lote.id,
                        fecha_vencimiento=lote.fecha_vencimiento,
                        dias_para_vencer=dias_para_vencer,
                        severity="ALTA" if dias_para_vencer <= 7 else "MEDIA",
                    )

    @staticmethod
    def _crear_alerta(
        producto_id,
        tipo_alerta,
        titulo,
        descripcion,
        stock_actual,
        stock_minimo=None,
        lote_id=None,
        fecha_vencimiento=None,
        dias_para_vencer=None,
        severity="MEDIA",
    ):
        """Crea una alerta si no existe una activa similar"""
        alerta_existente = AlertaInventario.query.filter_by(
            producto_id=producto_id,
            tipo_alerta=tipo_alerta,
            lote_id=lote_id,
            activa=True,
        ).first()

        if not alerta_existente:
            alerta = AlertaInventario(
                producto_id=producto_id,
                lote_id=lote_id,
                tipo_alerta=tipo_alerta,
                titulo=titulo,
                descripcion=descripcion,
                stock_actual=Decimal(str(stock_actual)),
                stock_minimo_requerido=(
                    Decimal(str(stock_minimo)) if stock_minimo else None
                ),
                fecha_vencimiento=fecha_vencimiento,
                dias_para_vencer=dias_para_vencer,
                severity=severity,
            )

            db = get_db()
            db.session.add(alerta)
            db.session.commit()

    @staticmethod
    def obtener_alertas_activas(filtro_tipo=None, filtro_severity=None):
        """Obtiene todas las alertas activas"""
        query = AlertaInventario.query.filter_by(activa=True)

        if filtro_tipo:
            query = query.filter_by(tipo_alerta=filtro_tipo)

        if filtro_severity:
            query = query.filter_by(severity=filtro_severity)

        alertas = query.order_by(AlertaInventario.fecha_alerta.desc()).all()

        return [alerta.to_dict() for alerta in alertas]

    @staticmethod
    def resolver_alerta(alerta_id, resuelto_por_id=None):
        """Marca una alerta como resuelta"""
        alerta = AlertaInventario.query.get(alerta_id)
        if alerta:
            alerta.activa = False
            alerta.resuelta_en = datetime.utcnow()
            alerta.resuelto_por_id = resuelto_por_id
            get_db().session.commit()
            return True
        return False
