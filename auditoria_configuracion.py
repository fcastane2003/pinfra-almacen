"""

AUDITORÍA COMPLETA DEL MÓDULO DE CONFIGURACIÓN

Script para analizar exhaustivamente el módulo de configuración del sistema Almacén PINFRA,
incluyendo estructura de datos, funcionalidades, consistencia y mejoras potenciales.

"""

import sqlite3
import json
import os
from datetime import datetime
from pathlib import Path


class AuditoriaConfiguracion:
    """Clase principal para la auditoría del módulo de configuración"""

    def __init__(self):
        self.db_path = "almacen_pinfra.db"
        self.resultados = {
            "fecha_auditoria": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modulo": "Configuración",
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
        """Ejecutar auditoría completa del módulo"""
        print("🚀 INICIANDO AUDITORÍA COMPLETA DEL MÓDULO CONFIGURACIÓN")
        print("=" * 60)

        if not self.conectar_db():
            return None

        try:
            # 1. Análisis de estructura
            self.analizar_estructura_configuracion()

            # 2. Análisis de funcionalidades
            self.analizar_funcionalidades_configuracion()

            # 3. Análisis de archivos
            self.analizar_archivos_configuracion()

            # 4. Análisis de consistencia
            self.analizar_consistencia_configuracion()

            # 5. Identificar mejoras
            self.identificar_mejoras()

            # 6. Generar reporte final
            self.generar_reporte_final()

            return self.resultados

        except Exception as e:
            print(f"❌ Error en auditoría: {e}")
            return None
        finally:
            if hasattr(self, "conn"):
                self.conn.close()

    def analizar_estructura_configuracion(self):
        """Analizar estructura de las tablas de configuración"""
        print("\n🔧 ANALIZANDO ESTRUCTURA DE CONFIGURACIÓN...")

        seccion = {}

        try:
            # Verificar tabla config_sistema
            cursor = self.conn.cursor()

            # Verificar si existe la tabla config_sistema
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='config_sistema'"
            )
            tabla_existe = cursor.fetchone()

            if tabla_existe:
                cursor.execute("SELECT COUNT(*) FROM config_sistema")
                count_config = cursor.fetchone()[0]

                # Obtener estructura de la tabla
                cursor.execute("PRAGMA table_info(config_sistema)")
                columnas_config = cursor.fetchall()

                seccion["config_sistema"] = {
                    "registros": count_config,
                    "columnas": [
                        {
                            "nombre": col[1],
                            "tipo": col[2],
                            "nullable": col[3] == 0,
                            "default": col[4],
                        }
                        for col in columnas_config
                    ],
                }
            else:
                seccion["config_sistema"] = {
                    "registros": 0,
                    "columnas": [],
                    "nota": "Tabla config_sistema no existe",
                }
                count_config = 0

            # Verificar tabla auditoria (usando tabla_afectada)
            cursor.execute(
                "SELECT COUNT(*) FROM auditoria WHERE tabla_afectada = 'config_sistema'"
            )
            count_auditoria = cursor.fetchone()[0]

            seccion["auditoria_configuracion"] = {"registros": count_auditoria}

            # Verificar archivos de configuración
            archivos_config = {}
            config_files = [
                "config/alerts_config.json",
                "config/rate_limiting_config.json",
                "src/config/config.py",
                "src/config/logging_config.py",
                "src/config/cache_config.py",
            ]

            for config_file in config_files:
                if os.path.exists(config_file):
                    size = os.path.getsize(config_file)
                    archivos_config[config_file] = f"{size} bytes"
                else:
                    archivos_config[config_file] = "No encontrado"

            seccion["archivos_configuracion"] = archivos_config

            print(
                f"✅ config_sistema: {count_config} registros, {len(seccion['config_sistema'].get('columnas', []))} columnas"
            )
            print(f"✅ auditoria_configuracion: {count_auditoria} registros")
            print(
                f"✅ archivos_configuracion: {len([f for f in archivos_config.values() if f != 'No encontrado'])} encontrados"
            )

        except Exception as e:
            print(f"❌ Error analizando estructura: {e}")
            seccion["error"] = str(e)

        self.resultados["secciones"]["estructura_configuracion"] = seccion

    def analizar_funcionalidades_configuracion(self):
        """Analizar funcionalidades del módulo de configuración"""
        print("\n⚙️ ANALIZANDO FUNCIONALIDADES DE CONFIGURACIÓN...")

        funcionalidades = {}

        try:
            cursor = self.conn.cursor()

            # Verificar si existe la tabla config_sistema
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='config_sistema'"
            )
            tabla_existe = cursor.fetchone()

            if tabla_existe:
                # Verificar configuraciones activas
                cursor.execute(
                    "SELECT COUNT(*) FROM config_sistema WHERE valor IS NOT NULL"
                )
                configs_activas = cursor.fetchone()[0]

                # Verificar tipos de configuración
                cursor.execute(
                    "SELECT tipo, COUNT(*) FROM config_sistema GROUP BY tipo"
                )
                tipos_config = cursor.fetchall()

                funcionalidades["configuraciones_activas"] = configs_activas
                funcionalidades["tipos_configuracion"] = dict(tipos_config)
            else:
                funcionalidades["configuraciones_activas"] = 0
                funcionalidades["tipos_configuracion"] = {}
                funcionalidades["nota"] = "Tabla config_sistema no existe"

            # Verificar respaldos recientes
            backup_dir = "respaldos"
            respaldos_recientes = 0
            if os.path.exists(backup_dir):
                respaldos = [
                    f for f in os.listdir(backup_dir) if f.startswith("respaldo_")
                ]
                respaldos_recientes = len(respaldos)

            funcionalidades["respaldos_recientes"] = respaldos_recientes

            # Verificar logs
            logs_dir = "logs"
            logs_presentes = False
            if os.path.exists(logs_dir):
                logs_files = [f for f in os.listdir(logs_dir) if f.endswith(".log")]
                logs_presentes = len(logs_files) > 0

            funcionalidades["sistema_logs"] = logs_presentes

            # Verificar integraciones (simulado - basado en archivos)
            integraciones = []
            if os.path.exists("src/config/azure_config.py"):
                integraciones.append("Azure")
            if os.path.exists("src/config/cache_config.py"):
                integraciones.append("Cache Redis")

            funcionalidades["integraciones_configuradas"] = integraciones

            print(
                f"✅ Configuraciones activas: {funcionalidades.get('configuraciones_activas', 0)}"
            )
            print(f"✅ Respaldos recientes: {respaldos_recientes}")
            print(f"✅ Sistema de logs: {'Activo' if logs_presentes else 'Inactivo'}")
            print(
                f"✅ Integraciones: {', '.join(integraciones) if integraciones else 'Ninguna'}"
            )

        except Exception as e:
            print(f"❌ Error analizando funcionalidades: {e}")
            funcionalidades["error"] = str(e)

        self.resultados["secciones"]["funcionalidades_configuracion"] = funcionalidades

    def analizar_archivos_configuracion(self):
        """Analizar archivos del módulo de configuración"""
        print("\n📁 ANALIZANDO ARCHIVOS DEL MÓDULO CONFIGURACIÓN...")

        archivos = {}

        try:
            archivos_analizar = [
                ("src/routes/configuracion.py", "Backend API"),
                ("templates/modules/configuracion.html", "Template principal"),
                ("static/js/configuracion.js", "JavaScript frontend"),
                ("src/config/config.py", "Configuración principal"),
                ("src/config/logging_config.py", "Configuración logs"),
                ("src/config/cache_config.py", "Configuración cache"),
                ("src/config/azure_config.py", "Configuración Azure"),
                ("config/alerts_config.json", "Configuración alertas"),
                ("config/rate_limiting_config.json", "Configuración rate limiting"),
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

        self.resultados["secciones"]["archivos_configuracion"] = archivos

    def analizar_consistencia_configuracion(self):
        """Analizar consistencia de la configuración"""
        print("\n🔍 ANALIZANDO CONSISTENCIA DE CONFIGURACIÓN...")

        consistencia = {"problemas_detectados": [], "recomendaciones": []}

        try:
            cursor = self.conn.cursor()

            # Verificar si existe la tabla config_sistema
            cursor.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='config_sistema'"
            )
            tabla_existe = cursor.fetchone()

            if tabla_existe:
                # Verificar configuraciones sin valor
                cursor.execute(
                    "SELECT COUNT(*) FROM config_sistema WHERE valor IS NULL OR valor = ''"
                )
                configs_sin_valor = cursor.fetchone()[0]

                if configs_sin_valor > 0:
                    consistencia["problemas_detectados"].append(
                        {
                            "tipo": "Configuraciones incompletas",
                            "descripcion": f"{configs_sin_valor} configuraciones sin valor asignado",
                            "severidad": "Media",
                        }
                    )

                # Verificar configuraciones duplicadas
                cursor.execute(
                    """
                    SELECT clave, COUNT(*) as count
                    FROM config_sistema
                    GROUP BY clave
                    HAVING count > 1
                """
                )
                duplicados = cursor.fetchall()

                if duplicados:
                    consistencia["problemas_detectados"].append(
                        {
                            "tipo": "Configuraciones duplicadas",
                            "descripcion": f"{len(duplicados)} claves duplicadas encontradas",
                            "severidad": "Alta",
                        }
                    )
            else:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Tabla faltante",
                        "descripcion": "La tabla config_sistema no existe en la base de datos",
                        "severidad": "Alta",
                    }
                )

            # Verificar archivos de configuración requeridos
            archivos_requeridos = [
                "src/config/config.py",
                "src/routes/configuracion.py",
                "templates/modules/configuracion.html",
            ]

            archivos_faltantes = []
            for archivo in archivos_requeridos:
                if not os.path.exists(archivo):
                    archivos_faltantes.append(archivo)

            if archivos_faltantes:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Archivos faltantes",
                        "descripcion": f"Archivos requeridos faltantes: {', '.join(archivos_faltantes)}",
                        "severidad": "Alta",
                    }
                )

            # Verificar permisos de archivos críticos
            archivos_criticos = [
                "config/alerts_config.json",
                "config/rate_limiting_config.json",
            ]
            for archivo in archivos_criticos:
                if os.path.exists(archivo):
                    # Verificar si es legible
                    try:
                        with open(archivo, "r", encoding="utf-8") as f:
                            json.load(f)
                    except:
                        consistencia["problemas_detectados"].append(
                            {
                                "tipo": "Archivo corrupto",
                                "descripcion": f"Archivo JSON corrupto: {archivo}",
                                "severidad": "Alta",
                            }
                        )

            print(
                f"✅ Problemas de consistencia encontrados: {len(consistencia['problemas_detectados'])}"
            )

        except Exception as e:
            print(f"❌ Error analizando consistencia: {e}")
            consistencia["error"] = str(e)

        self.resultados["secciones"]["consistencia_configuracion"] = consistencia

    def identificar_mejoras(self):
        """Identificar mejoras potenciales"""
        print("\n💡 IDENTIFICANDO MEJORAS POTENCIALES...")

        mejoras = []

        try:
            # Mejora 1: Sistema de versiones de configuración
            mejoras.append(
                {
                    "categoria": "Versionado",
                    "prioridad": "Media",
                    "descripcion": "Implementar versionado de configuraciones para rollback automático.",
                }
            )

            # Mejora 2: Validación en tiempo real
            mejoras.append(
                {
                    "categoria": "Validación",
                    "prioridad": "Alta",
                    "descripcion": "Agregar validación en tiempo real de configuraciones críticas.",
                }
            )

            # Mejora 3: Monitoreo de configuración
            mejoras.append(
                {
                    "categoria": "Monitoreo",
                    "prioridad": "Media",
                    "descripcion": "Implementar monitoreo automático de cambios en configuración.",
                }
            )

            # Mejora 4: Configuración por entorno
            mejoras.append(
                {
                    "categoria": "Entornos",
                    "prioridad": "Baja",
                    "descripcion": "Separar configuraciones por entorno (dev, staging, prod).",
                }
            )

            # Mejora 5: API de configuración externa
            mejoras.append(
                {
                    "categoria": "API",
                    "prioridad": "Media",
                    "descripcion": "Desarrollar API REST completa para gestión externa de configuración.",
                }
            )

            # Mejora 6: Encriptación de datos sensibles
            mejoras.append(
                {
                    "categoria": "Seguridad",
                    "prioridad": "Alta",
                    "descripcion": "Implementar encriptación automática para configuraciones sensibles.",
                }
            )

            # Mejora 7: Backup automático programado
            mejoras.append(
                {
                    "categoria": "Backup",
                    "prioridad": "Media",
                    "descripcion": "Sistema de backup automático programado de configuraciones.",
                }
            )

            # Mejora 8: Interfaz avanzada
            mejoras.append(
                {
                    "categoria": "UX",
                    "prioridad": "Baja",
                    "descripcion": "Mejorar interfaz con búsqueda, filtros y vista jerárquica.",
                }
            )

            # Mejora 9: Notificaciones de cambios
            mejoras.append(
                {
                    "categoria": "Comunicación",
                    "prioridad": "Baja",
                    "descripcion": "Implementar notificaciones automáticas cuando cambian configuraciones críticas.",
                }
            )

            # Mejora 10: Análisis de impacto
            mejoras.append(
                {
                    "categoria": "Análisis",
                    "prioridad": "Media",
                    "descripcion": "Agregar análisis de impacto antes de aplicar cambios de configuración.",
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
            estructura = self.resultados["secciones"].get(
                "estructura_configuracion", {}
            )
            funcionalidades = self.resultados["secciones"].get(
                "funcionalidades_configuracion", {}
            )
            archivos = self.resultados["secciones"].get("archivos_configuracion", {})
            consistencia = self.resultados["secciones"].get(
                "consistencia_configuracion", {}
            )
            mejoras = self.resultados["secciones"].get("mejoras_potenciales", [])

            resumen = {
                "configuraciones_total": estructura.get("config_sistema", {}).get(
                    "registros", 0
                ),
                "archivos_configuracion": len(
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
                "integraciones_activas": len(
                    funcionalidades.get("integraciones_configuradas", [])
                ),
                "respaldos_disponibles": funcionalidades.get("respaldos_recientes", 0),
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

            if problemas_criticos > 0:
                estado = "REQUIERE ATENCIÓN - Problemas críticos detectados"
            elif resumen["problemas_consistencia"] > 0:
                estado = "BUENO - Funcional con problemas menores"
            else:
                estado = "EXCELENTE - Sistema de configuración robusto y consistente"

            self.resultados["estado_general"] = estado

            print("✅ Reporte generado exitosamente")

        except Exception as e:
            print(f"❌ Error generando reporte: {e}")


def main():
    """Función principal"""
    auditoria = AuditoriaConfiguracion()
    reporte = auditoria.ejecutar_auditoria_completa()

    if reporte:
        # Guardar reporte en JSON
        with open("reporte_auditoria_configuracion.json", "w", encoding="utf-8") as f:
            json.dump(reporte, f, indent=2, ensure_ascii=False)

        # Mostrar resumen en consola
        print("\n📋 RESUMEN EJECUTIVO:")
        print(f"Estado General: {reporte['estado_general']}")
        print(f"Fecha: {reporte['fecha_auditoria']}")
        print(f"Versión: {reporte['version']}")

        resumen = reporte.get("resumen", {})
        print("\n📊 ESTADÍSTICAS:")
        print(f"• Configuraciones Total: {resumen.get('configuraciones_total', 0)}")
        print(f"• Archivos Configuración: {resumen.get('archivos_configuracion', 0)}")
        print(f"• Integraciones Activas: {resumen.get('integraciones_activas', 0)}")
        print(f"• Respaldos Disponibles: {resumen.get('respaldos_disponibles', 0)}")
        print(
            f"• Problemas de Consistencia: {resumen.get('problemas_consistencia', 0)}"
        )
        print(f"• Mejoras Identificadas: {resumen.get('mejoras_identificadas', 0)}")

        print("\n💾 Reporte guardado en: reporte_auditoria_configuracion.json")
    else:
        print("❌ Error en la auditoría")


if __name__ == "__main__":
    main()
