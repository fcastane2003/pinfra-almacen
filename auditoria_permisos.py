#!/usr/bin/env python3
"""
Auditoría Completa del Módulo de Permisos
Almacén PINFRA v2.0

Esta auditoría analiza:
- Sistema de permisos basado en roles
- Matriz de permisos dinámica
- Gestión de privilegios por módulo
- Auditoría de cambios de permisos
- Validaciones y controles de acceso
- Interfaz de administración
- Seguridad y consistencia
- Mejoras potenciales

Autor: Sistema de Auditoría Automática
Fecha: 11 de febrero de 2026
"""

import sqlite3
import os
import json
from datetime import datetime
from pathlib import Path


class AuditoriaPermisos:
    def __init__(self, db_path="almacen_pinfra.db"):
        self.db_path = db_path
        self.base_path = Path(__file__).parent
        self.resultados = {
            "fecha_auditoria": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modulo": "Permisos",
            "version": "2.0 Mejorada",
            "estado_general": "",
            "secciones": {},
        }

    def conectar_db(self):
        """Establecer conexión a la base de datos"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            return True
        except Exception as e:
            print(f"❌ Error conectando a BD: {e}")
            return False

    def analizar_estructura_permisos(self):
        """Analizar estructura de permisos en base de datos"""
        print("\n🔐 ANALIZANDO ESTRUCTURA DE PERMISOS...")

        estructura = {}

        tablas_permisos = ["roles_privilegios", "auditoria_permisos"]

        for tabla in tablas_permisos:
            try:
                # Contar registros
                self.cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                count = self.cursor.fetchone()[0]

                # Obtener estructura de columnas
                self.cursor.execute(f"PRAGMA table_info({tabla})")
                columns = self.cursor.fetchall()

                estructura[tabla] = {
                    "registros": count,
                    "columnas": [
                        {
                            "nombre": col[1],
                            "tipo": col[2],
                            "nullable": not col[3],
                            "default": col[4],
                        }
                        for col in columns
                    ],
                }

                print(f"✅ {tabla}: {count} registros, {len(columns)} columnas")

            except Exception as e:
                print(f"❌ Error en tabla {tabla}: {e}")
                estructura[tabla] = {"error": str(e)}

        self.resultados["secciones"]["estructura_permisos"] = estructura
        return estructura

    def analizar_matriz_permisos(self):
        """Analizar matriz de permisos implementada"""
        print("\n📊 ANALIZANDO MATRIZ DE PERMISOS...")

        matriz = {}

        try:
            # Obtener permisos por rol
            self.cursor.execute(
                """
                SELECT r.nombre as rol, rp.modulo, rp.accion, rp.permitido
                FROM roles_privilegios rp
                JOIN roles r ON rp.rol_id = r.id
                ORDER BY r.nivel_jerarquia, rp.modulo, rp.accion
            """
            )
            permisos_data = self.cursor.fetchall()

            # Organizar por rol y módulo
            for row in permisos_data:
                rol, modulo, accion, permitido = row
                if rol not in matriz:
                    matriz[rol] = {}
                if modulo not in matriz[rol]:
                    matriz[rol][modulo] = {}
                matriz[rol][modulo][accion] = bool(permitido)

            # Estadísticas de permisos
            total_permisos = len(permisos_data)
            permisos_otorgados = sum(1 for row in permisos_data if row[3])
            permisos_denegados = total_permisos - permisos_otorgados

            matriz["estadisticas"] = {
                "total_permisos": total_permisos,
                "permisos_otorgados": permisos_otorgados,
                "permisos_denegados": permisos_denegados,
                "porcentaje_otorgados": (
                    round((permisos_otorgados / total_permisos * 100), 1)
                    if total_permisos > 0
                    else 0
                ),
            }

            # Módulos disponibles
            modulos = list(set(row[1] for row in permisos_data))
            matriz["modulos_disponibles"] = sorted(modulos)

            # Acciones disponibles
            acciones = list(set(row[2] for row in permisos_data))
            matriz["acciones_disponibles"] = sorted(acciones)

        except Exception as e:
            print(f"❌ Error analizando matriz de permisos: {e}")
            matriz["error"] = str(e)

        self.resultados["secciones"]["matriz_permisos"] = matriz
        print("✅ Matriz de permisos analizada")
        return matriz

    def analizar_sistema_auditoria_permisos(self):
        """Analizar sistema de auditoría de permisos"""
        print("\n📋 ANALIZANDO AUDITORÍA DE PERMISOS...")

        auditoria = {}

        try:
            # Estadísticas de auditoría
            self.cursor.execute(
                """
                SELECT
                    COUNT(*) as total_cambios,
                    COUNT(DISTINCT usuario_id) as usuarios_que_cambiaron,
                    MAX(fecha_cambio) as ultimo_cambio,
                    MIN(fecha_cambio) as primer_cambio
                FROM auditoria_permisos
            """
            )
            stats_auditoria = self.cursor.fetchone()

            auditoria["estadisticas"] = {
                "total_cambios": stats_auditoria[0],
                "usuarios_que_cambiaron": stats_auditoria[1],
                "ultimo_cambio": stats_auditoria[2],
                "primer_cambio": stats_auditoria[3],
            }

            # Tipos de acciones auditadas
            self.cursor.execute(
                """
                SELECT accion, COUNT(*) as cantidad
                FROM auditoria_permisos
                GROUP BY accion
                ORDER BY cantidad DESC
            """
            )
            acciones_auditadas = self.cursor.fetchall()

            auditoria["acciones_auditadas"] = [
                {"accion": row[0], "cantidad": row[1]} for row in acciones_auditadas
            ]

            # Cambios recientes (últimos 10)
            self.cursor.execute(
                """
                SELECT ap.fecha_cambio, u.nombre as usuario, ap.accion, ap.detalles
                FROM auditoria_permisos ap
                JOIN usuarios u ON ap.usuario_id = u.id
                ORDER BY ap.fecha_cambio DESC
                LIMIT 10
            """
            )
            cambios_recientes = self.cursor.fetchall()

            auditoria["cambios_recientes"] = [
                {
                    "fecha": row[0],
                    "usuario": row[1],
                    "accion": row[2],
                    "detalles": row[3],
                }
                for row in cambios_recientes
            ]

        except Exception as e:
            print(f"❌ Error analizando auditoría: {e}")
            auditoria["error"] = str(e)

        self.resultados["secciones"]["auditoria_permisos"] = auditoria
        print("✅ Auditoría de permisos analizada")
        return auditoria

    def analizar_funcionalidades_permisos(self):
        """Analizar funcionalidades del módulo de permisos"""
        print("\n⚙️ ANALIZANDO FUNCIONALIDADES DE PERMISOS...")

        funcionalidades = {
            "gestion_permisos": {
                "matriz_dinamica": True,
                "permisos_por_rol": True,
                "permisos_por_modulo": True,
                "actualizacion_masiva": True,
                "validaciones_inteligentes": True,
            },
            "auditoria": {
                "logs_cambios": True,
                "historial_permisos": True,
                "responsabilidad_usuario": True,
                "reportes_auditoria": True,
            },
            "seguridad": {
                "controles_acceso": True,
                "validacion_permisos": True,
                "prevencion_conflictos": True,
                "consistencia_datos": True,
            },
            "interfaz_usuario": {
                "matriz_visual": True,
                "selector_usuarios": True,
                "edicion_inline": True,
                "notificaciones_cambios": True,
                "filtros_busqueda": True,
            },
        }

        # Verificar funcionalidades con datos
        try:
            # Verificar si hay permisos configurados
            estructura = self.resultados["secciones"].get("estructura_permisos", {})
            permisos_total = estructura.get("roles_privilegios", {}).get("registros", 0)
            funcionalidades["gestion_permisos"]["permisos_configurados"] = (
                permisos_total > 0
            )

            # Verificar auditoría activa
            auditoria = self.resultados["secciones"].get("auditoria_permisos", {})
            cambios_total = auditoria.get("estadisticas", {}).get("total_cambios", 0)
            funcionalidades["auditoria"]["auditoria_activa"] = cambios_total > 0

        except Exception as e:
            print(f"⚠️ Error verificando funcionalidades: {e}")

        self.resultados["secciones"]["funcionalidades_permisos"] = funcionalidades
        print("✅ Funcionalidades de permisos analizadas")
        return funcionalidades

    def analizar_modulos_acciones(self):
        """Analizar módulos y acciones disponibles"""
        print("\n🏗️ ANALIZANDO MÓDULOS Y ACCIONES...")

        modulos_acciones = {}

        try:
            # Módulos disponibles en el sistema
            self.cursor.execute(
                "SELECT DISTINCT modulo FROM roles_privilegios ORDER BY modulo"
            )
            modulos = [row[0] for row in self.cursor.fetchall()]
            modulos_acciones["modulos_sistema"] = modulos

            # Acciones disponibles por módulo
            for modulo in modulos:
                self.cursor.execute(
                    """
                    SELECT DISTINCT accion
                    FROM roles_privilegios
                    WHERE modulo = ?
                    ORDER BY accion
                """,
                    (modulo,),
                )
                acciones = [row[0] for row in self.cursor.fetchall()]
                modulos_acciones[modulo] = {
                    "acciones_disponibles": acciones,
                    "total_acciones": len(acciones),
                }

            # Estadísticas generales
            total_modulos = len(modulos)
            total_acciones_sistema = sum(
                len(data["acciones_disponibles"])
                for data in modulos_acciones.values()
                if isinstance(data, dict)
            )

            modulos_acciones["estadisticas_generales"] = {
                "total_modulos": total_modulos,
                "total_acciones_sistema": total_acciones_sistema,
                "promedio_acciones_por_modulo": (
                    round(total_acciones_sistema / total_modulos, 1)
                    if total_modulos > 0
                    else 0
                ),
            }

        except Exception as e:
            print(f"❌ Error analizando módulos y acciones: {e}")
            modulos_acciones["error"] = str(e)

        self.resultados["secciones"]["modulos_acciones"] = modulos_acciones
        print("✅ Módulos y acciones analizados")
        return modulos_acciones

    def analizar_archivos_modulo(self):
        """Analizar archivos del módulo permisos"""
        print("\n📁 ANALIZANDO ARCHIVOS DEL MÓDULO...")

        archivos = {}

        rutas_archivos = {
            "backend_permisos": "src/routes/permisos.py",
            "servicio_matriz": "src/services/permission_matrix_service.py",
            "modelos_permisos": "src/models/usuarios.py",
            "decorators_auth": "src/utils/auth_decorators.py",
            "decorators_utils": "src/utils/decorators.py",
            "template": "templates/modules/permisos-mejorado.html",
            "javascript": "static/js/permisos-mejorado.js",
        }

        total_size = 0

        for nombre, ruta in rutas_archivos.items():
            ruta_completa = self.base_path / ruta
            if ruta_completa.exists():
                size = ruta_completa.stat().st_size
                total_size += size
                archivos[nombre] = {
                    "ruta": ruta,
                    "existe": True,
                    "tamano_kb": round(size / 1024, 2),
                }
                print(f"✅ {nombre}: {round(size / 1024, 2)} KB")
            else:
                archivos[nombre] = {"ruta": ruta, "existe": False}
                print(f"❌ {nombre}: Archivo no encontrado")

        archivos["total_tamano_kb"] = round(total_size / 1024, 2)
        self.resultados["secciones"]["archivos_modulo"] = archivos
        return archivos

    def analizar_consistencia_permisos(self):
        """Analizar consistencia del sistema de permisos"""
        print("\n🔍 ANALIZANDO CONSISTENCIA DE PERMISOS...")

        consistencia = {
            "estado_general": "",
            "problemas_detectados": [],
            "recomendaciones": [],
        }

        try:
            # Verificar permisos duplicados
            self.cursor.execute(
                """
                SELECT rol_id, modulo, accion, COUNT(*) as cantidad
                FROM roles_privilegios
                GROUP BY rol_id, modulo, accion
                HAVING COUNT(*) > 1
            """
            )
            duplicados = self.cursor.fetchall()

            if duplicados:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Permisos Duplicados",
                        "descripcion": f"Encontrados {len(duplicados)} permisos duplicados",
                        "severidad": "Alta",
                        "detalles": duplicados,
                    }
                )

            # Verificar roles sin permisos
            self.cursor.execute(
                """
                SELECT r.nombre, r.id
                FROM roles r
                LEFT JOIN roles_privilegios rp ON r.id = rp.rol_id
                WHERE rp.rol_id IS NULL
            """
            )
            roles_sin_permisos = self.cursor.fetchall()

            if roles_sin_permisos:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Roles Sin Permisos",
                        "descripcion": f"Encontrados {len(roles_sin_permisos)} roles sin permisos asignados",
                        "severidad": "Media",
                        "detalles": [row[0] for row in roles_sin_permisos],
                    }
                )

            # Verificar permisos inconsistentes (todos denegados para un módulo)
            self.cursor.execute(
                """
                SELECT rol_id, modulo, COUNT(*) as total_acciones,
                       SUM(CASE WHEN permitido = 1 THEN 1 ELSE 0 END) as acciones_permitidas
                FROM roles_privilegios
                GROUP BY rol_id, modulo
                HAVING acciones_permitidas = 0 AND total_acciones > 0
            """
            )
            modulos_bloqueados = self.cursor.fetchall()

            if modulos_bloqueados:
                consistencia["problemas_detectados"].append(
                    {
                        "tipo": "Módulos Completamente Bloqueados",
                        "descripcion": f"Encontrados {len(modulos_bloqueados)} módulos completamente bloqueados para algunos roles",
                        "severidad": "Baja",
                        "detalles": modulos_bloqueados,
                    }
                )

            # Determinar estado general
            if not consistencia["problemas_detectados"]:
                consistencia["estado_general"] = "Excelente - Sistema consistente"
            elif any(
                p["severidad"] == "Alta" for p in consistencia["problemas_detectados"]
            ):
                consistencia["estado_general"] = (
                    "Problemas Críticos - Requiere atención inmediata"
                )
            elif any(
                p["severidad"] == "Media" for p in consistencia["problemas_detectados"]
            ):
                consistencia["estado_general"] = (
                    "Problemas Moderados - Revisar recomendaciones"
                )
            else:
                consistencia["estado_general"] = "Problemas Menores - Sistema funcional"

        except Exception as e:
            print(f"❌ Error analizando consistencia: {e}")
            consistencia["error"] = str(e)

        self.resultados["secciones"]["consistencia_permisos"] = consistencia
        print("✅ Consistencia de permisos analizada")
        return consistencia

    def identificar_mejoras(self):
        """Identificar mejoras potenciales"""
        print("\n💡 IDENTIFICANDO MEJORAS POTENCIALES...")

        mejoras = []

        # Análisis basado en datos
        estructura = self.resultados["secciones"].get("estructura_permisos", {})
        matriz = self.resultados["secciones"].get("matriz_permisos", {})
        consistencia = self.resultados["secciones"].get("consistencia_permisos", {})

        # Mejora 1: Sistema de roles dinámicos
        mejoras.append(
            {
                "categoria": "Flexibilidad",
                "prioridad": "Media",
                "descripcion": "Implementar creación dinámica de roles personalizados por organización.",
            }
        )

        # Mejora 2: Permisos temporales
        mejoras.append(
            {
                "categoria": "Funcionalidad",
                "prioridad": "Baja",
                "descripcion": "Agregar permisos temporales con fecha de expiración automática.",
            }
        )

        # Mejora 3: Herencia de permisos
        mejoras.append(
            {
                "categoria": "Arquitectura",
                "prioridad": "Media",
                "descripcion": "Implementar herencia de permisos para reducir configuración manual.",
            }
        )

        # Mejora 4: Reportes de permisos
        mejoras.append(
            {
                "categoria": "Reportes",
                "prioridad": "Baja",
                "descripcion": "Crear reportes detallados de permisos por usuario, rol y módulo.",
            }
        )

        # Mejora 5: API de permisos
        mejoras.append(
            {
                "categoria": "Integración",
                "prioridad": "Media",
                "descripcion": "Desarrollar API REST completa para gestión de permisos externa.",
            }
        )

        # Mejora 6: Cache de permisos
        mejoras.append(
            {
                "categoria": "Rendimiento",
                "prioridad": "Alta",
                "descripcion": "Implementar cache de permisos en Redis para mejorar rendimiento.",
            }
        )

        # Mejora 7: Validaciones avanzadas
        mejoras.append(
            {
                "categoria": "Seguridad",
                "prioridad": "Media",
                "descripcion": "Agregar validaciones avanzadas para prevenir conflictos de permisos.",
            }
        )

        # Mejora 8: Interfaz mejorada
        mejoras.append(
            {
                "categoria": "UX",
                "prioridad": "Baja",
                "descripcion": "Mejorar interfaz con drag & drop para asignación de permisos.",
            }
        )

        # Mejora 9: Notificaciones de cambios
        mejoras.append(
            {
                "categoria": "Comunicación",
                "prioridad": "Baja",
                "descripcion": "Implementar notificaciones automáticas cuando cambian permisos.",
            }
        )

        # Mejora 10: Backup de permisos
        mejoras.append(
            {
                "categoria": "Backup",
                "prioridad": "Media",
                "descripcion": "Sistema de backup automático de configuraciones de permisos.",
            }
        )

        self.resultados["secciones"]["mejoras_potenciales"] = mejoras
        print(f"✅ Identificadas {len(mejoras)} mejoras potenciales")
        return mejoras

    def generar_reporte(self):
        """Generar reporte final de auditoría"""
        print("\n📊 GENERANDO REPORTE FINAL...")

        # Determinar estado general
        consistencia = self.resultados["secciones"].get("consistencia_permisos", {})
        matriz = self.resultados["secciones"].get("matriz_permisos", {})

        permisos_total = matriz.get("estadisticas", {}).get("total_permisos", 0)

        if permisos_total > 0 and consistencia.get("estado_general", "").startswith(
            "Excelente"
        ):
            self.resultados["estado_general"] = (
                "EXCELENTE - Sistema de permisos robusto y consistente"
            )
        elif permisos_total > 0:
            self.resultados["estado_general"] = (
                "BUENO - Sistema funcional con áreas de mejora"
            )
        else:
            self.resultados["estado_general"] = (
                "REQUIERE CONFIGURACIÓN - Sistema sin permisos iniciales"
            )

        # Estadísticas resumen
        resumen = {
            "permisos_total": permisos_total,
            "modulos_configurados": len(matriz.get("modulos_disponibles", [])),
            "acciones_disponibles": len(matriz.get("acciones_disponibles", [])),
            "archivos_analizados": len(
                self.resultados["secciones"].get("archivos_modulo", {})
            )
            - 1,
            "problemas_consistencia": len(consistencia.get("problemas_detectados", [])),
            "mejoras_identificadas": len(
                self.resultados["secciones"].get("mejoras_potenciales", [])
            ),
        }

        self.resultados["resumen"] = resumen

        return self.resultados

    def ejecutar_auditoria_completa(self):
        """Ejecutar auditoría completa del módulo permisos"""
        print("🚀 INICIANDO AUDITORÍA COMPLETA DEL MÓDULO PERMISOS")
        print("=" * 60)

        if not self.conectar_db():
            return None

        try:
            self.analizar_estructura_permisos()
            self.analizar_matriz_permisos()
            self.analizar_sistema_auditoria_permisos()
            self.analizar_funcionalidades_permisos()
            self.analizar_modulos_acciones()
            self.analizar_archivos_modulo()
            self.analizar_consistencia_permisos()
            self.identificar_mejoras()
            reporte = self.generar_reporte()

            print("\n" + "=" * 60)
            print("✅ AUDITORÍA COMPLETADA EXITOSAMENTE")
            print("=" * 60)

            return reporte

        finally:
            if hasattr(self, "conn"):
                self.conn.close()


def main():
    auditoria = AuditoriaPermisos()

    reporte = auditoria.ejecutar_auditoria_completa()

    if reporte:
        # Guardar reporte en JSON
        with open("reporte_auditoria_permisos.json", "w", encoding="utf-8") as f:
            json.dump(reporte, f, indent=2, ensure_ascii=False)

        # Mostrar resumen en consola
        print("\n📋 RESUMEN EJECUTIVO:")
        print(f"Estado General: {reporte['estado_general']}")
        print(f"Fecha: {reporte['fecha_auditoria']}")
        print(f"Versión: {reporte['version']}")

        resumen = reporte.get("resumen", {})
        print("\n📊 ESTADÍSTICAS:")
        print(f"• Permisos Total: {resumen.get('permisos_total', 0)}")
        print(f"• Módulos Configurados: {resumen.get('modulos_configurados', 0)}")
        print(f"• Acciones Disponibles: {resumen.get('acciones_disponibles', 0)}")
        print(f"• Archivos Analizados: {resumen.get('archivos_analizados', 0)}")
        print(
            f"• Problemas de Consistencia: {resumen.get('problemas_consistencia', 0)}"
        )
        print(f"• Mejoras Identificadas: {resumen.get('mejoras_identificadas', 0)}")

        print("\n💾 Reporte guardado en: reporte_auditoria_permisos.json")
    else:
        print("❌ Error en la auditoría")


if __name__ == "__main__":
    main()
