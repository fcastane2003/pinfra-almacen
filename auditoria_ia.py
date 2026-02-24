"""

AUDITORÍA COMPLETA DEL MÓDULO DE IA

Script para analizar exhaustivamente el módulo de IA del sistema Almacén PINFRA,
incluyendo indicadores, predicciones, recomendaciones y funcionalidades de inteligencia artificial.

"""

import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path


class AuditoriaIA:
    """Clase principal para la auditoría del módulo de IA"""

    def __init__(self):
        self.db_path = "almacen_pinfra.db"
        self.resultados = {
            "fecha_auditoria": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modulo": "IA",
            "version": "2.0 Mejorada",
            "estado_general": "",
            "secciones": {},
        }

    def conectar_db(self):
        """Conectar a la base de datos"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            return True
        except Exception as e:
            print(f"❌ Error conectando a BD: {e}")
            return False

    def ejecutar_auditoria_completa(self):
        """Ejecutar auditoría completa del módulo IA"""
        print("🚀 INICIANDO AUDITORÍA COMPLETA DEL MÓDULO IA")
        print("=" * 55)

        if not self.conectar_db():
            return None

        try:
            # 1. Análisis de estructura de datos para IA
            self.analizar_estructura_ia()

            # 2. Análisis de funcionalidades de IA
            self.analizar_funcionalidades_ia()

            # 3. Análisis de algoritmos y predicciones
            self.analizar_algoritmos_predicciones()

            # 4. Análisis de archivos del módulo IA
            self.analizar_archivos_ia()

            # 5. Análisis de consistencia de IA
            self.analizar_consistencia_ia()

            # 6. Identificar mejoras
            self.identificar_mejoras()

            # 7. Generar reporte final
            self.generar_reporte_final()

            return self.resultados

        except Exception as e:
            print(f"❌ Error en auditoría: {e}")
            return None
        finally:
            if hasattr(self, "conn"):
                self.conn.close()

    def analizar_estructura_ia(self):
        """Analizar estructura de datos para funcionalidades de IA"""
        print("\n🧠 ANALIZANDO ESTRUCTURA DE DATOS PARA IA...")

        estructura = {}

        try:
            cursor = self.conn.cursor()

            # Verificar tablas base para análisis de IA
            tablas_base = {
                "productos": "Base para indicadores de inventario",
                "requisiciones": "Datos históricos para predicciones",
                "ordenes_compra": "Información de compras para análisis",
                "movimientos_inventario": "Historial para tendencias",
                "auditoria": "Registro de actividades para IA",
            }

            for tabla, descripcion in tablas_base.items():
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                    count = cursor.fetchone()[0]
                    cursor.execute(f"PRAGMA table_info({tabla})")
                    columnas = cursor.fetchall()
                    estructura[tabla] = {
                        "registros": count,
                        "columnas": len(columnas),
                        "descripcion": descripcion,
                        "disponible": True,
                    }
                except:
                    estructura[tabla] = {
                        "registros": 0,
                        "columnas": 0,
                        "descripcion": descripcion,
                        "disponible": False,
                    }

            # Verificar datos históricos suficientes para IA
            cursor.execute(
                "SELECT COUNT(*) FROM movimientos_inventario WHERE fecha >= date('now', '-90 days')"
            )
            movimientos_90_dias = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM requisiciones WHERE creado_en >= date('now', '-90 days')"
            )
            requisiciones_90_dias = cursor.fetchone()[0]

            estructura["datos_historicos"] = {
                "movimientos_90_dias": movimientos_90_dias,
                "requisiciones_90_dias": requisiciones_90_dias,
                "suficiente_para_ia": movimientos_90_dias > 100
                and requisiciones_90_dias > 10,
            }

            print(
                f"✅ Tablas base analizadas: {len([t for t in estructura.values() if isinstance(t, dict) and t.get('disponible', False)])} disponibles"
            )
            print(
                f"✅ Datos históricos suficientes: {'Sí' if estructura['datos_historicos']['suficiente_para_ia'] else 'No'}"
            )

        except Exception as e:
            print(f"❌ Error analizando estructura: {e}")
            estructura["error"] = str(e)

        self.resultados["secciones"]["estructura_ia"] = estructura

    def analizar_funcionalidades_ia(self):
        """Analizar funcionalidades del módulo IA"""
        print("\n⚡ ANALIZANDO FUNCIONALIDADES DE IA...")

        funcionalidades = {}

        try:
            cursor = self.conn.cursor()

            # Análisis de indicadores básicos
            cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual > 0")
            productos_activos = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM productos WHERE stock_actual <= stock_minimo"
            )
            productos_criticos = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(DISTINCT categoria_id) FROM productos")
            categorias_activas = cursor.fetchone()[0]

            # Análisis de rotación de productos
            cursor.execute(
                """
                SELECT COUNT(*) FROM productos p
                WHERE EXISTS (
                    SELECT 1 FROM movimientos_inventario m
                    WHERE m.producto_id = p.id
                    AND m.fecha >= date('now', '-30 days')
                )
            """
            )
            productos_rotacion = cursor.fetchone()[0]

            funcionalidades["indicadores_basicos"] = {
                "productos_activos": productos_activos,
                "productos_criticos": productos_criticos,
                "categorias_activas": categorias_activas,
                "productos_con_rotacion": productos_rotacion,
            }

            # Análisis de capacidad predictiva
            cursor.execute(
                "SELECT COUNT(*) FROM requisiciones WHERE creado_en >= date('now', '-60 days')"
            )
            requisiciones_recientes = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM ordenes_compra WHERE creado_en >= date('now', '-60 days')"
            )
            compras_recientes = cursor.fetchone()[0]

            funcionalidades["capacidad_predictiva"] = {
                "requisiciones_60_dias": requisiciones_recientes,
                "compras_60_dias": compras_recientes,
                "datos_para_prediccion": requisiciones_recientes > 20
                and compras_recientes > 5,
            }

            # Análisis de recomendaciones posibles
            cursor.execute("SELECT AVG(stock_actual) FROM productos")
            stock_promedio = cursor.fetchone()[0] or 0

            cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual = 0")
            productos_sin_stock = cursor.fetchone()[0]

            funcionalidades["recomendaciones"] = {
                "stock_promedio": round(stock_promedio, 2),
                "productos_sin_stock": productos_sin_stock,
                "necesita_recomendaciones": productos_sin_stock > 0
                or productos_criticos > 0,
            }

            print(f"✅ Productos activos: {productos_activos}")
            print(f"✅ Productos críticos: {productos_criticos}")
            print(f"✅ Categorías activas: {categorias_activas}")
            print(
                f"✅ Datos para predicción: {'Suficientes' if funcionalidades['capacidad_predictiva']['datos_para_prediccion'] else 'Insuficientes'}"
            )

        except Exception as e:
            print(f"❌ Error analizando funcionalidades: {e}")
            funcionalidades["error"] = str(e)

        self.resultados["secciones"]["funcionalidades_ia"] = funcionalidades

    def analizar_algoritmos_predicciones(self):
        """Analizar algoritmos y capacidad de predicción"""
        print("\n🔮 ANALIZANDO ALGORITMOS Y PREDICCIONES...")

        algoritmos = {}

        try:
            cursor = self.conn.cursor()

            # Análisis de patrones de demanda
            cursor.execute(
                """
                SELECT strftime('%Y-%m', creado_en) as mes,
                       COUNT(*) as total_requisiciones
                FROM requisiciones
                WHERE creado_en >= date('now', '-6 months')
                GROUP BY strftime('%Y-%m', creado_en)
                ORDER BY mes
            """
            )
            patrones_mensuales = cursor.fetchall()

            algoritmos["patrones_demanda"] = {
                "meses_analizados": len(patrones_mensuales),
                "datos_suficientes": len(patrones_mensuales) >= 3,
                "patron_consistente": len([p for p in patrones_mensuales if p[1] > 0])
                >= len(patrones_mensuales) * 0.7,
            }

            # Análisis de estacionalidad
            cursor.execute(
                """
                SELECT strftime('%m', creado_en) as mes,
                       COUNT(*) as total_requisiciones
                FROM requisiciones r
                WHERE creado_en >= date('now', '-1 year')
                GROUP BY strftime('%m', creado_en)
                ORDER BY mes
            """
            )
            estacionalidad = cursor.fetchall()

            algoritmos["estacionalidad"] = {
                "meses_completos": len(estacionalidad),
                "estacionalidad_detectable": len(estacionalidad) >= 6,
            }

            # Análisis de tendencias de valor
            cursor.execute(
                """
                SELECT strftime('%Y-%m', fecha) as mes,
                       SUM(CASE WHEN tipo = 'entrada' THEN cantidad ELSE 0 END) as entradas,
                       SUM(CASE WHEN tipo = 'salida' THEN cantidad ELSE 0 END) as salidas
                FROM movimientos_inventario
                WHERE fecha >= date('now', '-6 months')
                GROUP BY strftime('%Y-%m', fecha)
                ORDER BY mes
            """
            )
            tendencias_valor = cursor.fetchall()

            algoritmos["tendencias_valor"] = {
                "periodos_analizados": len(tendencias_valor),
                "tendencia_calculable": len(tendencias_valor) >= 3,
            }

            # Algoritmos disponibles
            algoritmos["algoritmos_disponibles"] = [
                "Cálculo de KPIs básicos",
                "Análisis de rotación de productos",
                "Detección de stock crítico",
                "Predicción simple de demanda",
                "Análisis de tendencias",
                "Recomendaciones automáticas",
            ]

            print(
                f"✅ Patrones de demanda: {'Analizables' if algoritmos['patrones_demanda']['datos_suficientes'] else 'Insuficientes'}"
            )
            print(
                f"✅ Estacionalidad: {'Detectable' if algoritmos['estacionalidad']['estacionalidad_detectable'] else 'No detectable'}"
            )
            print(
                f"✅ Tendencias: {'Calculables' if algoritmos['tendencias_valor']['tendencia_calculable'] else 'No calculables'}"
            )

        except Exception as e:
            print(f"❌ Error analizando algoritmos: {e}")
            algoritmos["error"] = str(e)

        self.resultados["secciones"]["algoritmos_predicciones"] = algoritmos

    def analizar_archivos_ia(self):
        """Analizar archivos del módulo IA"""
        print("\n📁 ANALIZANDO ARCHIVOS DEL MÓDULO IA...")

        archivos = {}

        try:
            archivos_analizar = [
                ("src/routes/ia.py", "API de indicadores y análisis"),
                ("src/routes/prediccion.py", "API de predicciones"),
                ("templates/modules/ia.html", "Interfaz de IA"),
                ("static/js/ia.js", "JavaScript principal IA"),
                ("static/js/ia_indicadores.js", "JavaScript indicadores"),
                (
                    "static/js/alertas_recomendaciones.js",
                    "Sistema de alertas y recomendaciones",
                ),
            ]

            total_size = 0
            archivos_encontrados = 0

            for file_path, descripcion in archivos_analizar:
                if os.path.exists(file_path):
                    size = os.path.getsize(file_path)
                    total_size += size
                    archivos_encontrados += 1
                    archivos[file_path] = {
                        "size": f"{size} bytes",
                        "descripcion": descripcion,
                        "existe": True,
                    }
                else:
                    archivos[file_path] = {
                        "size": "0 bytes",
                        "descripcion": descripcion,
                        "existe": False,
                    }

            print(
                f"✅ Archivos encontrados: {archivos_encontrados}/{len(archivos_analizar)}"
            )
            print(f"✅ Tamaño total: {total_size:,} bytes")

        except Exception as e:
            print(f"❌ Error analizando archivos: {e}")
            archivos["error"] = str(e)

        self.resultados["secciones"]["archivos_ia"] = archivos

    def analizar_consistencia_ia(self):
        """Analizar consistencia del módulo IA"""
        print("\n🔍 ANALIZANDO CONSISTENCIA DE IA...")

        consistencia = {"problemas_detectados": [], "recomendaciones": []}

        try:
            # Verificar archivos requeridos
            archivos_criticos = [
                "src/routes/ia.py",
                "templates/modules/ia.html",
                "static/js/ia.js",
            ]

            archivos_faltantes = []
            for archivo in archivos_criticos:
                if not os.path.exists(archivo):
                    archivos_faltantes.append(archivo)

            if archivos_faltantes:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Archivos críticos faltantes",
                        "descripcion": f"Archivos esenciales faltantes: {', '.join(archivos_faltantes)}",
                        "severidad": "Alta",
                    }
                )

            # Verificar datos suficientes para IA
            cursor = self.conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM productos")
            total_productos = cursor.fetchone()[0]

            cursor.execute(
                "SELECT COUNT(*) FROM movimientos_inventario WHERE fecha >= date('now', '-30 days')"
            )
            movimientos_recientes = cursor.fetchone()[0]

            if total_productos < 10:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Datos insuficientes",
                        "descripcion": f"Pocos productos para análisis IA: {total_productos} productos",
                        "severidad": "Media",
                    }
                )

            if movimientos_recientes < 50:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Historial limitado",
                        "descripcion": f"Pocos movimientos recientes: {movimientos_recientes} en 30 días",
                        "severidad": "Media",
                    }
                )

            # Verificar consistencia de datos para predicciones
            cursor.execute(
                """
                SELECT COUNT(*) FROM productos
                WHERE stock_actual IS NULL OR costo_unitario IS NULL OR stock_minimo IS NULL
            """
            )
            productos_incompletos = cursor.fetchone()[0]

            if productos_incompletos > 0:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Datos incompletos",
                        "descripcion": f"Productos con datos faltantes: {productos_incompletos}",
                        "severidad": "Media",
                    }
                )

            print(
                f"✅ Problemas de consistencia encontrados: {len(consistencia['problemas_detectados'])}"
            )

        except Exception as e:
            print(f"❌ Error analizando consistencia: {e}")
            consistencia["error"] = str(e)

        self.resultados["secciones"]["consistencia_ia"] = consistencia

    def identificar_mejoras(self):
        """Identificar mejoras potenciales para el módulo IA"""
        print("\n💡 IDENTIFICANDO MEJORAS POTENCIALES...")

        mejoras = []

        try:
            # Mejora 1: Machine Learning avanzado
            mejoras.append(
                {
                    "categoria": "Machine Learning",
                    "prioridad": "Alta",
                    "descripcion": "Implementar algoritmos de ML para predicciones más precisas (regresión, series temporales).",
                }
            )

            # Mejora 2: Modelo de datos específico para IA
            mejoras.append(
                {
                    "categoria": "Base de Datos",
                    "prioridad": "Media",
                    "descripcion": "Crear tablas específicas para almacenar modelos entrenados y métricas de IA.",
                }
            )

            # Mejora 3: API de IA externa
            mejoras.append(
                {
                    "categoria": "Integración",
                    "prioridad": "Media",
                    "descripcion": "Desarrollar API REST completa para integraciones externas de IA.",
                }
            )

            # Mejora 4: Dashboard de IA avanzado
            mejoras.append(
                {
                    "categoria": "Visualización",
                    "prioridad": "Baja",
                    "descripcion": "Crear dashboard interactivo con gráficos avanzados y análisis en tiempo real.",
                }
            )

            # Mejora 5: Alertas inteligentes
            mejoras.append(
                {
                    "categoria": "Automatización",
                    "prioridad": "Alta",
                    "descripcion": "Sistema de alertas automáticas basado en patrones detectados por IA.",
                }
            )

            # Mejora 6: Análisis predictivo avanzado
            mejoras.append(
                {
                    "categoria": "Predicción",
                    "prioridad": "Media",
                    "descripcion": "Implementar análisis predictivo multivariante considerando múltiples factores.",
                }
            )

            # Mejora 7: Cache inteligente
            mejoras.append(
                {
                    "categoria": "Rendimiento",
                    "prioridad": "Media",
                    "descripcion": "Implementar cache inteligente para cálculos de IA frecuentemente usados.",
                }
            )

            # Mejora 8: Exportación de modelos
            mejoras.append(
                {
                    "categoria": "Portabilidad",
                    "prioridad": "Baja",
                    "descripcion": "Permitir exportación e importación de modelos de predicción entrenados.",
                }
            )

            # Mejora 9: Validación cruzada
            mejoras.append(
                {
                    "categoria": "Calidad",
                    "prioridad": "Alta",
                    "descripcion": "Implementar validación cruzada y métricas de precisión para predicciones.",
                }
            )

            # Mejora 10: IA explicable
            mejoras.append(
                {
                    "categoria": "Transparencia",
                    "prioridad": "Media",
                    "descripcion": "Agregar explicaciones detalladas de cómo se generan las recomendaciones y predicciones.",
                }
            )

            print(f"✅ Identificadas {len(mejoras)} mejoras potenciales")

        except Exception as e:
            print(f"❌ Error identificando mejoras: {e}")
            mejoras = [{"error": str(e)}]

        self.resultados["secciones"]["mejoras_potenciales"] = mejoras

    def generar_reporte_final(self):
        """Generar reporte final de la auditoría"""
        print("\n📊 GENERANDO REPORTE FINAL...")

        try:
            # Calcular estadísticas generales
            estructura = self.resultados["secciones"].get("estructura_ia", {})
            funcionalidades = self.resultados["secciones"].get("funcionalidades_ia", {})
            algoritmos = self.resultados["secciones"].get("algoritmos_predicciones", {})
            archivos = self.resultados["secciones"].get("archivos_ia", {})
            consistencia = self.resultados["secciones"].get("consistencia_ia", {})
            mejoras = self.resultados["secciones"].get("mejoras_potenciales", [])

            resumen = {
                "tablas_base_disponibles": len(
                    [
                        t
                        for t in estructura.values()
                        if isinstance(t, dict) and t.get("disponible", False)
                    ]
                ),
                "productos_activos": funcionalidades.get("indicadores_basicos", {}).get(
                    "productos_activos", 0
                ),
                "algoritmos_disponibles": len(
                    algoritmos.get("algoritmos_disponibles", [])
                ),
                "archivos_ia": len(
                    [
                        f
                        for f in archivos.values()
                        if isinstance(f, dict) and f.get("existe", False)
                    ]
                ),
                "problemas_consistencia": len(
                    consistencia.get("problemas_detectados", [])
                ),
                "mejoras_identificadas": len(mejoras),
                "capacidad_predictiva": funcionalidades.get(
                    "capacidad_predictiva", {}
                ).get("datos_para_prediccion", False),
            }

            self.resultados["resumen"] = resumen

            # Determinar estado general
            problemas_criticos = len(
                [
                    p
                    for p in consistencia.get("problemas_detectados", [])
                    if p.get("severidad") == "Alta"
                ]
            )

            datos_suficientes = estructura.get("datos_historicos", {}).get(
                "suficiente_para_ia", False
            ) and funcionalidades.get("capacidad_predictiva", {}).get(
                "datos_para_prediccion", False
            )

            if problemas_criticos > 0:
                estado = "REQUIERE ATENCIÓN - Problemas críticos detectados"
            elif not datos_suficientes:
                estado = "LIMITADO - Datos insuficientes para IA completa"
            elif resumen["problemas_consistencia"] > 0:
                estado = "FUNCIONAL - Con oportunidades de mejora"
            else:
                estado = "EXCELENTE - Sistema de IA completo y funcional"

            self.resultados["estado_general"] = estado

            print("✅ Reporte generado exitosamente")

        except Exception as e:
            print(f"❌ Error generando reporte: {e}")


def main():
    """Función principal"""
    auditoria = AuditoriaIA()
    reporte = auditoria.ejecutar_auditoria_completa()

    if reporte:
        # Guardar reporte en JSON
        with open("reporte_auditoria_ia.json", "w", encoding="utf-8") as f:
            json.dump(reporte, f, indent=2, ensure_ascii=False)

        # Mostrar resumen en consola
        print("\n📋 RESUMEN EJECUTIVO:")
        print(f"Estado General: {reporte['estado_general']}")
        print(f"Fecha: {reporte['fecha_auditoria']}")
        print(f"Versión: {reporte['version']}")

        resumen = reporte.get("resumen", {})
        print("\n📊 ESTADÍSTICAS:")
        print(f"• Tablas Base Disponibles: {resumen.get('tablas_base_disponibles', 0)}")
        print(f"• Productos Activos: {resumen.get('productos_activos', 0)}")
        print(f"• Algoritmos Disponibles: {resumen.get('algoritmos_disponibles', 0)}")
        print(f"• Archivos IA: {resumen.get('archivos_ia', 0)}")
        print(
            f"• Capacidad Predictiva: {'Buena' if resumen.get('capacidad_predictiva', False) else 'Limitada'}"
        )
        print(
            f"• Problemas de Consistencia: {resumen.get('problemas_consistencia', 0)}"
        )
        print(f"• Mejoras Identificadas: {resumen.get('mejoras_identificadas', 0)}")

        print("\n💾 Reporte guardado en: reporte_auditoria_ia.json")
    else:
        print("❌ Error en la auditoría")


if __name__ == "__main__":
    main()
