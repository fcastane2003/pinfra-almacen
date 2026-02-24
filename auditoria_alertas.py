#!/usr/bin/env python3
"""
Auditoría Completa del Módulo de Alertas - Almacén PINFRA
Versión: 1.0
Fecha: 2024
Autor: Sistema de Auditoría Automatizada

Este script realiza una auditoría exhaustiva del módulo de alertas,
validando su funcionalidad, estructura de datos y capacidades.
"""

import os
import sys
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import traceback


class AlertasAuditor:
    def __init__(self, db_path="almacen_pinfra.db"):
        self.db_path = db_path
        self.resultados = {
            "modulo": "Alertas",
            "fecha_auditoria": datetime.now().isoformat(),
            "estado_general": "DESCONOCIDO",
            "detalles": {},
            "problemas": [],
            "recomendaciones": [],
            "estadisticas": {},
            "mejoras_potenciales": [],
        }

    def conectar_db(self):
        """Establece conexión con la base de datos"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            return True
        except Exception as e:
            self.resultados["problemas"].append(f"Error de conexión DB: {str(e)}")
            return False

    def verificar_estructura_tablas(self):
        """Verifica la estructura de las tablas relacionadas con alertas"""
        print("🔍 Verificando estructura de tablas de alertas...")

        tablas_esperadas = [
            "alertas",
            "alertas_configuracion",
            "alertas_historial",
            "alertas_tipos",
            "alertas_notificaciones",
        ]

        tablas_encontradas = []
        estructuras = {}

        try:
            cursor = self.conn.cursor()

            # Obtener todas las tablas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            todas_tablas = [row[0] for row in cursor.fetchall()]

            for tabla in tablas_esperadas:
                if tabla in todas_tablas:
                    tablas_encontradas.append(tabla)

                    # Obtener estructura de la tabla
                    cursor.execute(f"PRAGMA table_info({tabla})")
                    columnas = cursor.fetchall()
                    estructuras[tabla] = [
                        {
                            "nombre": col[1],
                            "tipo": col[2],
                            "not_null": bool(col[3]),
                            "default": col[4],
                            "pk": bool(col[5]),
                        }
                        for col in columnas
                    ]
                else:
                    self.resultados["problemas"].append(f"Tabla faltante: {tabla}")

            self.resultados["detalles"]["estructuras_tablas"] = {
                "tablas_encontradas": len(tablas_encontradas),
                "tablas_esperadas": len(tablas_esperadas),
                "estructuras": estructuras,
            }

            return len(tablas_encontradas) > 0

        except Exception as e:
            self.resultados["problemas"].append(f"Error verificando tablas: {str(e)}")
            return False

    def analizar_datos_alertas(self):
        """Analiza los datos de alertas existentes"""
        print("📊 Analizando datos de alertas...")

        try:
            cursor = self.conn.cursor()

            # Contar alertas por tipo
            alertas_por_tipo = {}
            total_alertas = 0

            if self.tabla_existe("alertas"):
                cursor.execute(
                    """
                    SELECT tipo_alerta, COUNT(*) as cantidad,
                           COUNT(CASE WHEN activo = 1 THEN 1 END) as activas,
                           COUNT(CASE WHEN resuelta = 1 THEN 1 END) as resueltas
                    FROM alertas
                    GROUP BY tipo_alerta
                """
                )

                for row in cursor.fetchall():
                    tipo = row[0] or "SIN_TIPO"
                    alertas_por_tipo[tipo] = {
                        "total": row[1],
                        "activas": row[2],
                        "resueltas": row[3],
                    }
                    total_alertas += row[1]

            # Alertas recientes (últimos 30 días)
            alertas_recientes = 0
            if self.tabla_existe("alertas"):
                cursor.execute(
                    """
                    SELECT COUNT(*) FROM alertas
                    WHERE fecha_creacion >= date('now', '-30 days')
                """
                )
                alertas_recientes = cursor.fetchone()[0]

            # Alertas críticas
            alertas_criticas = 0
            if self.tabla_existe("alertas"):
                cursor.execute(
                    """
                    SELECT COUNT(*) FROM alertas
                    WHERE prioridad = 'CRITICA' AND activo = 1
                """
                )
                alertas_criticas = cursor.fetchone()[0]

            self.resultados["estadisticas"].update(
                {
                    "total_alertas": total_alertas,
                    "alertas_por_tipo": alertas_por_tipo,
                    "alertas_recientes": alertas_recientes,
                    "alertas_criticas": alertas_criticas,
                }
            )

            return True

        except Exception as e:
            self.resultados["problemas"].append(f"Error analizando datos: {str(e)}")
            return False

    def verificar_configuracion_alertas(self):
        """Verifica la configuración de alertas del sistema"""
        print("⚙️ Verificando configuración de alertas...")

        try:
            cursor = self.conn.cursor()

            configuraciones = {}

            if self.tabla_existe("alertas_configuracion"):
                cursor.execute("SELECT COUNT(*) FROM alertas_configuracion")
                total_config = cursor.fetchone()[0]

                cursor.execute(
                    """
                    SELECT tipo_alerta, activa, umbral_minimo, umbral_maximo
                    FROM alertas_configuracion
                    WHERE activa = 1
                """
                )

                config_activas = []
                for row in cursor.fetchall():
                    config_activas.append(
                        {
                            "tipo": row[0],
                            "umbral_minimo": row[1],
                            "umbral_maximo": row[2],
                        }
                    )

                configuraciones = {
                    "total_configuraciones": total_config,
                    "configuraciones_activas": len(config_activas),
                    "detalles_config_activas": config_activas,
                }

            self.resultados["detalles"]["configuracion"] = configuraciones
            return True

        except Exception as e:
            self.resultados["problemas"].append(
                f"Error verificando configuración: {str(e)}"
            )
            return False

    def analizar_historial_notificaciones(self):
        """Analiza el historial de notificaciones"""
        print("📈 Analizando historial de notificaciones...")

        try:
            cursor = self.conn.cursor()

            historial = {}

            if self.tabla_existe("alertas_historial"):
                # Notificaciones por período
                cursor.execute(
                    """
                    SELECT
                        strftime('%Y-%m', fecha_envio) as mes,
                        COUNT(*) as cantidad
                    FROM alertas_historial
                    WHERE fecha_envio >= date('now', '-6 months')
                    GROUP BY strftime('%Y-%m', fecha_envio)
                    ORDER BY mes DESC
                """
                )

                notif_por_mes = {row[0]: row[1] for row in cursor.fetchall()}

                # Tipos de notificación más comunes
                cursor.execute(
                    """
                    SELECT tipo_notificacion, COUNT(*) as cantidad
                    FROM alertas_historial
                    GROUP BY tipo_notificacion
                    ORDER BY cantidad DESC
                    LIMIT 5
                """
                )

                tipos_comunes = {row[0]: row[1] for row in cursor.fetchall()}

                historial = {
                    "notificaciones_por_mes": notif_por_mes,
                    "tipos_notificacion_comunes": tipos_comunes,
                }

            self.resultados["detalles"]["historial"] = historial
            return True

        except Exception as e:
            self.resultados["problemas"].append(f"Error analizando historial: {str(e)}")
            return False

    def verificar_integracion_modulos(self):
        """Verifica la integración con otros módulos del sistema"""
        print("🔗 Verificando integración con otros módulos...")

        integraciones = {}

        try:
            cursor = self.conn.cursor()

            # Verificar relación con productos
            if self.tabla_existe("productos") and self.tabla_existe("alertas"):
                cursor.execute(
                    """
                    SELECT COUNT(DISTINCT a.producto_id)
                    FROM alertas a
                    WHERE a.producto_id IS NOT NULL
                """
                )
                productos_con_alertas = cursor.fetchone()[0]
                integraciones["productos_con_alertas"] = productos_con_alertas

            # Verificar relación con usuarios
            if self.tabla_existe("usuarios") and self.tabla_existe(
                "alertas_notificaciones"
            ):
                cursor.execute(
                    """
                    SELECT COUNT(DISTINCT an.usuario_id)
                    FROM alertas_notificaciones an
                """
                )
                usuarios_notificados = cursor.fetchone()[0]
                integraciones["usuarios_notificados"] = usuarios_notificados

            # Verificar relación con movimientos
            if self.tabla_existe("movimientos") and self.tabla_existe("alertas"):
                cursor.execute(
                    """
                    SELECT COUNT(*) FROM alertas
                    WHERE tipo_alerta LIKE '%MOVIMIENTO%'
                """
                )
                alertas_movimientos = cursor.fetchone()[0]
                integraciones["alertas_movimientos"] = alertas_movimientos

            self.resultados["detalles"]["integraciones"] = integraciones
            return True

        except Exception as e:
            self.resultados["problemas"].append(
                f"Error verificando integraciones: {str(e)}"
            )
            return False

    def analizar_tipos_alertas(self):
        """Analiza los tipos de alertas disponibles"""
        print("🏷️ Analizando tipos de alertas...")

        try:
            cursor = self.conn.cursor()

            tipos_alertas = {}

            if self.tabla_existe("alertas_tipos"):
                cursor.execute(
                    """
                    SELECT tipo, descripcion, prioridad_default, activa
                    FROM alertas_tipos
                    ORDER BY tipo
                """
                )

                for row in cursor.fetchall():
                    tipos_alertas[row[0]] = {
                        "descripcion": row[1],
                        "prioridad_default": row[2],
                        "activa": bool(row[3]),
                    }

            self.resultados["detalles"]["tipos_alertas"] = tipos_alertas
            return True

        except Exception as e:
            self.resultados["problemas"].append(f"Error analizando tipos: {str(e)}")
            return False

    def evaluar_funcionalidad_general(self):
        """Evalúa la funcionalidad general del módulo"""
        print("🎯 Evaluando funcionalidad general...")

        # Verificar archivos relacionados
        archivos_alertas = [
            "src/routes/alertas.py",
            "src/models/alertas.py",
            "src/services/alertas_service.py",
            "templates/alertas.html",
            "static/js/alertas.js",
        ]

        archivos_encontrados = []
        for archivo in archivos_alertas:
            if os.path.exists(archivo):
                archivos_encontrados.append(archivo)
            else:
                self.resultados["problemas"].append(f"Archivo faltante: {archivo}")

        self.resultados["detalles"]["archivos"] = {
            "esperados": len(archivos_alertas),
            "encontrados": len(archivos_encontrados),
            "lista_archivos": archivos_encontrados,
        }

        # Evaluar estado general
        problemas_criticos = len(
            [
                p
                for p in self.resultados["problemas"]
                if any(
                    keyword in p.lower()
                    for keyword in ["faltante", "error", "no existe"]
                )
            ]
        )

        if problemas_criticos == 0:
            self.resultados["estado_general"] = "EXCELENTE"
        elif problemas_criticos <= 2:
            self.resultados["estado_general"] = "BUENO"
        else:
            self.resultados["estado_general"] = "REQUIERE_ATENCION"

    def generar_recomendaciones(self):
        """Genera recomendaciones basadas en el análisis"""
        print("💡 Generando recomendaciones...")

        recomendaciones = []

        # Recomendaciones basadas en estructura
        if (
            self.resultados["detalles"]
            .get("estructuras_tablas", {})
            .get("tablas_encontradas", 0)
            < 3
        ):
            recomendaciones.append(
                {
                    "categoria": "Base de Datos",
                    "prioridad": "Alta",
                    "descripcion": "Completar la estructura de tablas de alertas faltantes",
                }
            )

        # Recomendaciones basadas en configuración
        config = self.resultados["detalles"].get("configuracion", {})
        if config.get("configuraciones_activas", 0) == 0:
            recomendaciones.append(
                {
                    "categoria": "Configuración",
                    "prioridad": "Alta",
                    "descripcion": "Configurar alertas activas para monitoreo del sistema",
                }
            )

        # Recomendaciones basadas en datos
        stats = self.resultados["estadisticas"]
        if stats.get("total_alertas", 0) == 0:
            recomendaciones.append(
                {
                    "categoria": "Datos",
                    "prioridad": "Media",
                    "descripcion": "Poblar datos de alertas para testing y validación",
                }
            )

        # Recomendaciones generales
        recomendaciones.extend(
            [
                {
                    "categoria": "Automatización",
                    "prioridad": "Alta",
                    "descripcion": "Implementar sistema de alertas automáticas basado en reglas configurables",
                },
                {
                    "categoria": "Notificaciones",
                    "prioridad": "Media",
                    "descripcion": "Implementar múltiples canales de notificación (email, SMS, push)",
                },
                {
                    "categoria": "Dashboard",
                    "prioridad": "Media",
                    "descripcion": "Crear dashboard de monitoreo de alertas en tiempo real",
                },
                {
                    "categoria": "Escalabilidad",
                    "prioridad": "Baja",
                    "descripcion": "Implementar sistema de escalada de alertas por niveles de prioridad",
                },
                {
                    "categoria": "Historial",
                    "prioridad": "Media",
                    "descripcion": "Mejorar sistema de historial con filtros avanzados y exportación",
                },
                {
                    "categoria": "Integración",
                    "prioridad": "Alta",
                    "descripcion": "Integrar alertas con IA para predicción de eventos críticos",
                },
            ]
        )

        self.resultados["recomendaciones"] = recomendaciones

    def tabla_existe(self, nombre_tabla):
        """Verifica si una tabla existe en la base de datos"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
                (nombre_tabla,),
            )
            return cursor.fetchone() is not None
        except:
            return False

    def ejecutar_auditoria(self):
        """Ejecuta la auditoría completa"""
        print("🚀 Iniciando auditoría del módulo de Alertas...")
        print("=" * 60)

        if not self.conectar_db():
            print("❌ Error: No se pudo conectar a la base de datos")
            return False

        try:
            # Ejecutar verificaciones
            pasos = [
                self.verificar_estructura_tablas,
                self.analizar_datos_alertas,
                self.verificar_configuracion_alertas,
                self.analizar_historial_notificaciones,
                self.verificar_integracion_modulos,
                self.analizar_tipos_alertas,
                self.evaluar_funcionalidad_general,
                self.generar_recomendaciones,
            ]

            for paso in pasos:
                try:
                    paso()
                except Exception as e:
                    print(f"⚠️ Error en {paso.__name__}: {str(e)}")
                    self.resultados["problemas"].append(
                        f"Error en {paso.__name__}: {str(e)}"
                    )

            # Guardar resultados
            self.guardar_resultados()

            print("=" * 60)
            print(
                f"✅ Auditoría completada - Estado: {self.resultados['estado_general']}"
            )
            print(f"📊 Problemas encontrados: {len(self.resultados['problemas'])}")
            print(f"💡 Recomendaciones: {len(self.resultados['recomendaciones'])}")

            return True

        except Exception as e:
            print(f"❌ Error general en auditoría: {str(e)}")
            self.resultados["problemas"].append(f"Error general: {str(e)}")
            return False
        finally:
            if hasattr(self, "conn"):
                self.conn.close()

    def guardar_resultados(self):
        """Guarda los resultados de la auditoría en un archivo JSON"""
        try:
            nombre_archivo = f"reporte_auditoria_alertas.json"
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                json.dump(self.resultados, f, indent=2, ensure_ascii=False)

            print(f"📄 Resultados guardados en: {nombre_archivo}")

        except Exception as e:
            print(f"❌ Error guardando resultados: {str(e)}")


def main():
    """Función principal"""
    print("🔍 AUDITORÍA COMPLETA - MÓDULO DE ALERTAS")
    print("Almacén PINFRA")
    print("=" * 60)

    # Verificar que existan archivos de base
    if not os.path.exists("almacen_pinfra.db"):
        print("❌ Error: Base de datos 'almacen_pinfra.db' no encontrada")
        sys.exit(1)

    # Ejecutar auditoría
    auditor = AlertasAuditor()
    exito = auditor.ejecutar_auditoria()

    if exito:
        print("\n✅ Auditoría del módulo de Alertas completada exitosamente")
    else:
        print("\n❌ La auditoría encontró problemas críticos")
        sys.exit(1)


if __name__ == "__main__":
    main()
