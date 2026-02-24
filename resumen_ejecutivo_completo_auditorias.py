#!/usr/bin/env python3
"""
RESUMEN EJECUTIVO COMPLETO - AUDITORÍAS DEL SISTEMA ALMACÉN PINFRA
Versión: 1.0
Fecha: 2024
Autor: Sistema de Auditoría Consolidada

Este script consolida todos los reportes de auditoría individuales
en un resumen ejecutivo completo del estado del sistema.
"""

import os
import json
from datetime import datetime
from collections import defaultdict


class ResumenEjecutivoAuditorias:
    def __init__(self):
        self.reportes = {}
        self.resumen_consolidado = {
            "titulo": "RESUMEN EJECUTIVO COMPLETO - AUDITORÍAS SISTEMA ALMACÉN PINFRA",
            "fecha_generacion": datetime.now().isoformat(),
            "modulos_auditados": [],
            "estado_general_sistema": "DESCONOCIDO",
            "estadisticas_globales": {},
            "problemas_criticos": [],
            "recomendaciones_prioritarias": [],
            "modulos_por_estado": {},
            "cobertura_funcional": {},
            "proxima_acciones": [],
        }

    def cargar_reportes_auditoria(self):
        """Carga todos los reportes de auditoría disponibles"""
        archivos_reportes = [
            "reporte_auditoria_requisiciones.json",
            "reporte_auditoria_compras.json",
            "reporte_auditoria_reportes.json",
            "reporte_auditoria_usuarios.json",
            "reporte_auditoria_permisos.json",
            "reporte_auditoria_configuracion.json",
            "reporte_auditoria_ia.json",
            "reporte_auditoria_alertas.json",
        ]

        for archivo in archivos_reportes:
            if os.path.exists(archivo):
                try:
                    with open(archivo, "r", encoding="utf-8") as f:
                        reporte = json.load(f)
                        modulo = reporte.get(
                            "modulo",
                            archivo.replace("reporte_auditoria_", "").replace(
                                ".json", ""
                            ),
                        )
                        self.reportes[modulo] = reporte
                        print(f"✅ Reporte cargado: {modulo}")
                except Exception as e:
                    print(f"❌ Error cargando {archivo}: {str(e)}")
            else:
                print(f"⚠️ Reporte no encontrado: {archivo}")

    def analizar_estados_modulos(self):
        """Analiza los estados de todos los módulos auditados"""
        estados = defaultdict(int)
        modulos_por_estado = defaultdict(list)

        for modulo, reporte in self.reportes.items():
            estado = reporte.get("estado_general", "DESCONOCIDO")

            # Normalizar estados para consistencia
            if "EXCELENTE" in estado.upper():
                estado_normalizado = "EXCELENTE"
            elif "BUENO" in estado.upper():
                estado_normalizado = "BUENO"
            elif "ATENCION" in estado.upper() or "REQUIERE" in estado.upper():
                estado_normalizado = "REQUIERE_ATENCION"
            else:
                estado_normalizado = "DESCONOCIDO"

            estados[estado_normalizado] += 1
            modulos_por_estado[estado_normalizado].append(modulo)

        self.resumen_consolidado["modulos_por_estado"] = dict(modulos_por_estado)
        self.resumen_consolidado["estadisticas_globales"]["distribucion_estados"] = (
            dict(estados)
        )

        # Determinar estado general del sistema
        if estados.get("EXCELENTE", 0) >= 5:  # Mayoría excelente
            self.resumen_consolidado["estado_general_sistema"] = "EXCELENTE"
        elif (
            estados.get("EXCELENTE", 0) + estados.get("BUENO", 0) >= 6
        ):  # Mayoría buena
            self.resumen_consolidado["estado_general_sistema"] = "BUENO"
        elif estados.get("REQUIERE_ATENCION", 0) >= 3:  # Varios requieren atención
            self.resumen_consolidado["estado_general_sistema"] = "REQUIERE_ATENCION"
        else:
            self.resumen_consolidado["estado_general_sistema"] = "CRITICO"

    def consolidar_problemas_criticos(self):
        """Consolida los problemas críticos de todos los módulos"""
        problemas_criticos = []

        for modulo, reporte in self.reportes.items():
            problemas = reporte.get("problemas", [])
            for problema in problemas:
                if any(
                    keyword in problema.lower()
                    for keyword in [
                        "faltante",
                        "error",
                        "no existe",
                        "crítico",
                        "critico",
                    ]
                ):
                    problemas_criticos.append({"modulo": modulo, "problema": problema})

        self.resumen_consolidado["problemas_criticos"] = problemas_criticos[
            :10
        ]  # Top 10

    def consolidar_recomendaciones(self):
        """Consolida las recomendaciones más importantes"""
        recomendaciones_por_prioridad = defaultdict(list)

        for modulo, reporte in self.reportes.items():
            recomendaciones = reporte.get("recomendaciones", [])
            for rec in recomendaciones:
                prioridad = rec.get("prioridad", "Media")
                recomendaciones_por_prioridad[prioridad].append(
                    {
                        "modulo": modulo,
                        "categoria": rec.get("categoria", "General"),
                        "descripcion": rec.get("descripcion", ""),
                    }
                )

        # Ordenar por prioridad y tomar las más importantes
        orden_prioridad = {"Alta": 0, "Media": 1, "Baja": 2}
        todas_recomendaciones = []
        for prioridad in ["Alta", "Media", "Baja"]:
            recomendaciones_prioridad = recomendaciones_por_prioridad[prioridad]
            todas_recomendaciones.extend(
                recomendaciones_prioridad[:3]
            )  # Máximo 3 por prioridad

        self.resumen_consolidado["recomendaciones_prioritarias"] = (
            todas_recomendaciones[:10]
        )

    def analizar_cobertura_funcional(self):
        """Analiza la cobertura funcional del sistema"""
        cobertura = {
            "modulos_core": [
                "Requisiciones",
                "Compras",
                "Reportes",
                "Usuarios",
                "Permisos",
                "Configuración",
            ],
            "modulos_avanzados": ["IA", "Alertas"],
            "funcionalidades_criticas": {
                "autenticacion": True,
                "autorizacion": True,
                "auditoria": True,
                "reportes": True,
                "inventario": True,
                "compras": True,
                "requisiciones": True,
            },
        }

        # Verificar integridad de módulos core
        modulos_core_operativos = 0
        for modulo in cobertura["modulos_core"]:
            if modulo in self.reportes:
                estado = self.reportes[modulo].get("estado_general", "")
                # Considerar operativo si es excelente o bueno
                if "EXCELENTE" in estado.upper() or "BUENO" in estado.upper():
                    modulos_core_operativos += 1

        cobertura["modulos_core_operativos"] = modulos_core_operativos
        cobertura["total_modulos_core"] = len(cobertura["modulos_core"])
        cobertura["porcentaje_operativos"] = (
            modulos_core_operativos / len(cobertura["modulos_core"])
        ) * 100

        self.resumen_consolidado["cobertura_funcional"] = cobertura

    def generar_proximas_acciones(self):
        """Genera las próximas acciones recomendadas"""
        acciones = []

        # Acciones basadas en estado general
        estado_sistema = self.resumen_consolidado["estado_general_sistema"]

        if estado_sistema == "EXCELENTE":
            acciones.extend(
                [
                    "✅ Sistema listo para producción",
                    "📈 Implementar mejoras de IA identificadas",
                    "🔧 Completar módulo de Alertas",
                    "📊 Establecer monitoreo continuo",
                    "🎯 Planificar expansiones futuras",
                ]
            )
        elif estado_sistema == "BUENO":
            acciones.extend(
                [
                    "🔧 Resolver problemas críticos identificados",
                    "📈 Implementar recomendaciones de alta prioridad",
                    "✅ Completar testing de integración",
                    "📊 Establecer métricas de monitoreo",
                    "🎯 Validar rendimiento en carga",
                ]
            )
        else:
            acciones.extend(
                [
                    "🚨 Resolver problemas críticos inmediatamente",
                    "🔧 Completar módulos faltantes",
                    "✅ Implementar testing exhaustivo",
                    "📞 Consultar con equipo de desarrollo",
                    "⏰ Re-evaluar fecha de producción",
                ]
            )

        # Acciones específicas por módulo
        for modulo, reporte in self.reportes.items():
            if reporte.get("estado_general") == "REQUIERE_ATENCION":
                acciones.append(f"🔧 Completar implementación del módulo {modulo}")

        self.resumen_consolidado["proxima_acciones"] = acciones[:8]  # Top 8 acciones

    def calcular_estadisticas_globales(self):
        """Calcula estadísticas globales del sistema"""
        stats = {
            "total_modulos_auditados": len(self.reportes),
            "modulos_excelentes": 0,
            "modulos_buenos": 0,
            "modulos_requiere_atencion": 0,
            "total_problemas": 0,
            "total_recomendaciones": 0,
        }

        for modulo, reporte in self.reportes.items():
            estado = reporte.get("estado_general", "")

            # Normalizar estado para estadísticas
            if "EXCELENTE" in estado.upper():
                stats["modulos_excelentes"] += 1
            elif "BUENO" in estado.upper():
                stats["modulos_buenos"] += 1
            elif "ATENCION" in estado.upper() or "REQUIERE" in estado.upper():
                stats["modulos_requiere_atencion"] += 1

            stats["total_problemas"] += len(reporte.get("problemas", []))
            stats["total_recomendaciones"] += len(reporte.get("recomendaciones", []))

        stats["porcentaje_completitud"] = (
            len(self.reportes) / 8
        ) * 100  # 8 módulos totales

        self.resumen_consolidado["estadisticas_globales"].update(stats)
        self.resumen_consolidado["modulos_auditados"] = list(self.reportes.keys())

    def generar_resumen_ejecutivo(self):
        """Genera el resumen ejecutivo completo"""
        print("🔍 GENERANDO RESUMEN EJECUTIVO COMPLETO")
        print("=" * 80)

        # Cargar datos
        self.cargar_reportes_auditoria()

        if not self.reportes:
            print("❌ No se encontraron reportes de auditoría")
            return False

        # Ejecutar análisis
        self.analizar_estados_modulos()
        self.consolidar_problemas_criticos()
        self.consolidar_recomendaciones()
        self.analizar_cobertura_funcional()
        self.generar_proximas_acciones()
        self.calcular_estadisticas_globales()

        # Guardar resumen
        self.guardar_resumen()

        # Mostrar resumen en consola
        self.mostrar_resumen_consola()

        return True

    def guardar_resumen(self):
        """Guarda el resumen ejecutivo en un archivo JSON"""
        try:
            nombre_archivo = "resumen_ejecutivo_completo_auditorias.json"
            with open(nombre_archivo, "w", encoding="utf-8") as f:
                json.dump(self.resumen_consolidado, f, indent=2, ensure_ascii=False)

            print(f"📄 Resumen guardado en: {nombre_archivo}")

        except Exception as e:
            print(f"❌ Error guardando resumen: {str(e)}")

    def mostrar_resumen_consola(self):
        """Muestra un resumen ejecutivo en la consola"""
        print("\n" + "=" * 80)
        print("📊 RESUMEN EJECUTIVO - SISTEMA ALMACÉN PINFRA")
        print("=" * 80)

        print(
            f"📅 Fecha de Generación: {self.resumen_consolidado['fecha_generacion'][:10]}"
        )
        print(
            f"📈 Estado General del Sistema: {self.resumen_consolidado['estado_general_sistema']}"
        )

        print(f"\n📊 ESTADÍSTICAS GLOBALES:")
        stats = self.resumen_consolidado["estadisticas_globales"]
        print(f"   • Módulos Auditados: {stats.get('total_modulos_auditados', 0)}/8")
        print(f"   • Excelentes: {stats.get('modulos_excelentes', 0)}")
        print(f"   • Buenos: {stats.get('modulos_buenos', 0)}")
        print(f"   • Requieren Atención: {stats.get('modulos_requiere_atencion', 0)}")
        print(f"   • Total Problemas: {stats.get('total_problemas', 0)}")
        print(f"   • Total Recomendaciones: {stats.get('total_recomendaciones', 0)}")

        print(f"\n🏗️ COBERTURA FUNCIONAL:")
        cob = self.resumen_consolidado["cobertura_funcional"]
        print(
            f"   • Módulos Core Operativos: {cob.get('modulos_core_operativos', 0)}/{cob.get('total_modulos_core', 0)}"
        )
        print(f"   • Porcentaje Operativos: {cob.get('porcentaje_operativos', 0):.1f}%")

        print(
            f"\n🚨 PROBLEMAS CRÍTICOS ({len(self.resumen_consolidado['problemas_criticos'])}):"
        )
        for i, prob in enumerate(self.resumen_consolidado["problemas_criticos"][:5], 1):
            print(f"   {i}. [{prob['modulo']}] {prob['problema']}")

        print(f"\n💡 PRÓXIMAS ACCIONES:")
        for i, accion in enumerate(self.resumen_consolidado["proxima_acciones"], 1):
            print(f"   {i}. {accion}")

        print("\n" + "=" * 80)
        print("✅ Resumen Ejecutivo Completado")
        print("=" * 80)


def main():
    """Función principal"""
    print("🔍 RESUMEN EJECUTIVO COMPLETO - AUDITORÍAS ALMACÉN PINFRA")
    print("Generando análisis consolidado de todos los módulos...")
    print("=" * 80)

    resumen = ResumenEjecutivoAuditorias()
    exito = resumen.generar_resumen_ejecutivo()

    if exito:
        print("\n✅ Resumen Ejecutivo generado exitosamente")
        print("📄 Archivo: resumen_ejecutivo_completo_auditorias.json")
    else:
        print("\n❌ Error generando el resumen ejecutivo")
        exit(1)


if __name__ == "__main__":
    main()
