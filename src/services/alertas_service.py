#!/usr/bin/env python3
"""

Servicio Completo de Alertas

Almacén PINFRA v2.0

Servicio que maneja la lógica completa del módulo de alertas:
- Generación automática de alertas
- Gestión de notificaciones
- Configuración de reglas
- Historial de envíos

"""

from src.models.alertas import (
    Alerta,
    AlertaTipo,
    AlertaConfiguracion,
    AlertaNotificacion,
    AlertaHistorial,
    PrediccionDemanda,
)
from src.models import Producto, Usuario, MovimientoInventario, Requisicion
from src.models import db
from datetime import datetime, timedelta
from sqlalchemy import and_, or_, func
import json
import logging

logger = logging.getLogger(__name__)


class AlertasService:
    """Servicio principal para gestión de alertas"""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def verificar_alertas_automaticas(self):
        """Verificar y generar alertas automáticas según configuraciones"""
        try:
            self.logger.info("🔍 Iniciando verificación de alertas automáticas...")

            configuraciones = AlertaConfiguracion.query.filter_by(activa=True).all()
            alertas_generadas = 0

            for config in configuraciones:
                alertas_config = self._verificar_condicion_alerta(config)
                alertas_generadas += alertas_config

            self.logger.info(
                f"✅ Verificación completada. Alertas generadas: {alertas_generadas}"
            )
            return alertas_generadas

        except Exception as e:
            self.logger.error(f"❌ Error en verificación automática: {str(e)}")
            return 0

    def _verificar_condicion_alerta(self, config):
        """Verificar condición específica de alerta"""
        alertas_generadas = 0

        try:
            if config.tipo_alerta == "STOCK_BAJO":
                alertas_generadas = self._verificar_stock_bajo(config)
            elif config.tipo_alerta == "STOCK_CRITICO":
                alertas_generadas = self._verificar_stock_critico(config)
            elif config.tipo_alerta == "CADUCIDAD_PROXIMA":
                alertas_generadas = self._verificar_caducidad_proxima(config)
            elif config.tipo_alerta == "MOVIMIENTO_INUSUAL":
                alertas_generadas = self._verificar_movimiento_inusual(config)
            elif config.tipo_alerta == "EXCESO_ENTREGA":
                alertas_generadas = self._verificar_exceso_entrega(config)

        except Exception as e:
            self.logger.error(f"Error verificando {config.tipo_alerta}: {str(e)}")

        return alertas_generadas

    def _verificar_stock_bajo(self, config):
        """Verificar productos con stock bajo"""
        productos = Producto.query.filter(
            and_(
                Producto.activo == True,
                Producto.stock_actual < Producto.stock_minimo,
                Producto.stock_actual > 0,
            )
        ).all()

        alertas_generadas = 0
        for producto in productos:
            # Verificar si ya existe alerta activa
            alerta_existente = Alerta.query.filter(
                and_(
                    Alerta.tipo == "STOCK_BAJO",
                    Alerta.producto_id == producto.id,
                    Alerta.estado == "ACTIVA",
                )
            ).first()

            if not alerta_existente:
                alerta = Alerta(
                    tipo="STOCK_BAJO",
                    titulo=f"Stock bajo: {producto.nombre}",
                    descripcion=f"El producto {producto.nombre} tiene stock bajo. "
                    f"Actual: {producto.stock_actual}, Mínimo: {producto.stock_minimo}",
                    prioridad="ALTA",
                    producto_id=producto.id,
                    datos_adicionales={
                        "stock_actual": producto.stock_actual,
                        "stock_minimo": producto.stock_minimo,
                        "codigo": producto.codigo,
                    },
                )
                db.session.add(alerta)
                alertas_generadas += 1

        db.session.commit()
        return alertas_generadas

    def _verificar_stock_critico(self, config):
        """Verificar productos sin stock"""
        productos = Producto.query.filter(
            and_(Producto.activo == True, Producto.stock_actual <= 0)
        ).all()

        alertas_generadas = 0
        for producto in productos:
            alerta_existente = Alerta.query.filter(
                and_(
                    Alerta.tipo == "STOCK_CRITICO",
                    Alerta.producto_id == producto.id,
                    Alerta.estado == "ACTIVA",
                )
            ).first()

            if not alerta_existente:
                alerta = Alerta(
                    tipo="STOCK_CRITICO",
                    titulo=f"Stock crítico: {producto.nombre}",
                    descripcion=f"El producto {producto.nombre} está sin stock disponible.",
                    prioridad="CRITICA",
                    producto_id=producto.id,
                    datos_adicionales={
                        "stock_actual": producto.stock_actual,
                        "codigo": producto.codigo,
                    },
                )
                db.session.add(alerta)
                alertas_generadas += 1

        db.session.commit()
        return alertas_generadas

    def _verificar_caducidad_proxima(self, config):
        """Verificar productos próximos a caducar"""
        fecha_limite = datetime.now() + timedelta(days=30)

        productos = Producto.query.filter(
            and_(
                Producto.activo == True,
                Producto.fecha_caducidad <= fecha_limite.date(),
                Producto.fecha_caducidad >= datetime.now().date(),
            )
        ).all()

        alertas_generadas = 0
        for producto in productos:
            alerta_existente = Alerta.query.filter(
                and_(
                    Alerta.tipo == "CADUCIDAD_PROXIMA",
                    Alerta.producto_id == producto.id,
                    Alerta.estado == "ACTIVA",
                )
            ).first()

            if not alerta_existente:
                dias_restantes = (producto.fecha_caducidad - datetime.now().date()).days
                alerta = Alerta(
                    tipo="CADUCIDAD_PROXIMA",
                    titulo=f"Caducidad próxima: {producto.nombre}",
                    descripcion=f"El producto {producto.nombre} caduca en {dias_restantes} días.",
                    prioridad="MEDIA",
                    producto_id=producto.id,
                    datos_adicionales={
                        "fecha_caducidad": producto.fecha_caducidad.isoformat(),
                        "dias_restantes": dias_restantes,
                        "codigo": producto.codigo,
                    },
                )
                db.session.add(alerta)
                alertas_generadas += 1

        db.session.commit()
        return alertas_generadas

    def _verificar_movimiento_inusual(self, config):
        """Verificar movimientos inusuales (placeholder)"""
        # Esta funcionalidad se puede implementar más adelante
        # con análisis de patrones de movimiento
        return 0

    def _verificar_exceso_entrega(self, config):
        """Verificar excesos de entrega (placeholder)"""
        # Esta funcionalidad se puede implementar más adelante
        # analizando recepciones vs órdenes de compra
        return 0

    def enviar_notificaciones_alertas(self):
        """Enviar notificaciones para alertas activas"""
        try:
            self.logger.info("📤 Enviando notificaciones de alertas...")

            alertas = Alerta.query.filter_by(estado="ACTIVA").all()
            notificaciones_enviadas = 0

            for alerta in alertas:
                notificaciones_enviadas += self._enviar_notificaciones_alerta(alerta)

            self.logger.info(f"✅ Notificaciones enviadas: {notificaciones_enviadas}")
            return notificaciones_enviadas

        except Exception as e:
            self.logger.error(f"❌ Error enviando notificaciones: {str(e)}")
            return 0

    def _enviar_notificaciones_alerta(self, alerta):
        """Enviar notificaciones para una alerta específica"""
        notificaciones_enviadas = 0

        try:
            # Obtener usuarios a notificar (por ahora todos los usuarios activos)
            usuarios = Usuario.query.filter_by(activo=True).all()

            for usuario in usuarios:
                # Verificar si ya existe notificación
                notificacion_existente = AlertaNotificacion.query.filter(
                    and_(
                        AlertaNotificacion.alerta_id == alerta.id,
                        AlertaNotificacion.usuario_id == usuario.id,
                    )
                ).first()

                if not notificacion_existente:
                    # Crear notificación
                    notificacion = AlertaNotificacion(
                        alerta_id=alerta.id, usuario_id=usuario.id
                    )
                    db.session.add(notificacion)

                    # Crear registro en historial
                    historial = AlertaHistorial(
                        alerta_id=alerta.id,
                        tipo_notificacion="DASHBOARD",
                        destinatario=f"Usuario {usuario.nombre}",
                        canal="dashboard",
                        mensaje=alerta.titulo,
                        estado="ENVIADA",
                    )
                    historial.marcar_como_enviada()
                    db.session.add(historial)

                    notificaciones_enviadas += 1

            db.session.commit()

        except Exception as e:
            self.logger.error(
                f"Error enviando notificación para alerta {alerta.id}: {str(e)}"
            )
            db.session.rollback()

        return notificaciones_enviadas

    def obtener_alertas_usuario(self, usuario_id, solo_no_leidas=False):
        """Obtener alertas para un usuario específico"""
        try:
            query = AlertaNotificacion.query.filter_by(usuario_id=usuario_id)

            if solo_no_leidas:
                query = query.filter_by(leida=False)

            notificaciones = (
                query.join(Alerta).order_by(Alerta.fecha_creacion.desc()).all()
            )

            return [self._formatear_notificacion(n) for n in notificaciones]

        except Exception as e:
            self.logger.error(
                f"Error obteniendo alertas usuario {usuario_id}: {str(e)}"
            )
            return []

    def _formatear_notificacion(self, notificacion):
        """Formatear notificación para respuesta"""
        return {
            "id": notificacion.id,
            "alerta": notificacion.alerta.to_dict(),
            "leida": notificacion.leida,
            "fecha_lectura": (
                notificacion.fecha_lectura.isoformat()
                if notificacion.fecha_lectura
                else None
            ),
            "fecha_creacion": (
                notificacion.fecha_creacion.isoformat()
                if notificacion.fecha_creacion
                else None
            ),
        }

    def marcar_notificacion_leida(self, notificacion_id, usuario_id):
        """Marcar notificación como leída"""
        try:
            notificacion = AlertaNotificacion.query.filter(
                and_(
                    AlertaNotificacion.id == notificacion_id,
                    AlertaNotificacion.usuario_id == usuario_id,
                )
            ).first()

            if notificacion:
                notificacion.marcar_como_leida()
                db.session.commit()
                return True

            return False

        except Exception as e:
            self.logger.error(f"Error marcando notificación leída: {str(e)}")
            db.session.rollback()
            return False

    def resolver_alerta(self, alerta_id, usuario_id):
        """Resolver una alerta"""
        try:
            alerta = Alerta.query.get(alerta_id)
            if alerta:
                alerta.marcar_como_resuelta(usuario_id)
                db.session.commit()
                return True
            return False

        except Exception as e:
            self.logger.error(f"Error resolviendo alerta {alerta_id}: {str(e)}")
            db.session.rollback()
            return False

    def obtener_estadisticas_alertas(self):
        """Obtener estadísticas generales de alertas"""
        try:
            stats = {}

            # Total de alertas por estado
            estados = (
                db.session.query(Alerta.estado, func.count(Alerta.id))
                .group_by(Alerta.estado)
                .all()
            )

            stats["alertas_por_estado"] = {estado: count for estado, count in estados}

            # Total de alertas por tipo
            tipos = (
                db.session.query(Alerta.tipo, func.count(Alerta.id))
                .group_by(Alerta.tipo)
                .all()
            )

            stats["alertas_por_tipo"] = {tipo: count for tipo, count in tipos}

            # Alertas de hoy
            hoy = datetime.now().date()
            alertas_hoy = Alerta.query.filter(
                func.date(Alerta.fecha_creacion) == hoy
            ).count()

            stats["alertas_hoy"] = alertas_hoy

            # Alertas críticas activas
            criticas_activas = Alerta.query.filter(
                and_(Alerta.prioridad == "CRITICA", Alerta.estado == "ACTIVA")
            ).count()

            stats["criticas_activas"] = criticas_activas

            return stats

        except Exception as e:
            self.logger.error(f"Error obteniendo estadísticas: {str(e)}")
            return {}

    def limpiar_alertas_resueltas_antiguas(self, dias=30):
        """Limpiar alertas resueltas antiguas"""
        try:
            fecha_limite = datetime.now() - timedelta(days=dias)

            alertas_antiguas = Alerta.query.filter(
                and_(
                    Alerta.estado.in_(["RESUELTA", "IGNORADA"]),
                    Alerta.fecha_resolucion <= fecha_limite,
                )
            ).all()

            eliminadas = 0
            for alerta in alertas_antiguas:
                # Eliminar notificaciones y historial relacionados
                AlertaNotificacion.query.filter_by(alerta_id=alerta.id).delete()
                AlertaHistorial.query.filter_by(alerta_id=alerta.id).delete()

                db.session.delete(alerta)
                eliminadas += 1

            db.session.commit()
            self.logger.info(
                f"✅ Limpieza completada. Alertas eliminadas: {eliminadas}"
            )
            return eliminadas

        except Exception as e:
            self.logger.error(f"Error en limpieza: {str(e)}")
            db.session.rollback()
            return 0


# Instancia global del servicio
alertas_service = AlertasService()
