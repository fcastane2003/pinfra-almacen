#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANALIZADOR DE LIMPIEZA - FASE 2
Identifica scripts duplicados, archivos antiguos y candidatos avanzados a eliminación
"""

import os
import glob
import time
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
import re


def analizar_fase2_limpieza():
    """Análisis avanzado para Fase 2 de limpieza"""

    print("🧹 ANALIZANDO SISTEMA PARA LIMPIEZA - FASE 2")
    print("=" * 60)

    # Categorías avanzadas para Fase 2
    categorias_fase2 = {
        "scripts_duplicados": {
            "patrones": [
                # Scripts con números al final (versiones)
                r".*_v\d+\.py$",
                r".*_version\d+\.py$",
                r".*_\d+\.py$",
                # Scripts de corrección específicos ya aplicados
                r"corregir_.*\.py$",
                r"fix_.*\.py$",
                # Scripts de investigación/debugging
                r"investigar_.*\.py$",
                r"analisis_.*\.py$",
                r"verificar_.*\.py$",
                r"check_.*\.py$",
                r"validar_.*\.py$",
                # Scripts temporales
                r".*_temp\.py$",
                r".*_temporal\.py$",
                r"prueba_.*\.py$",
                r"test_.*\.py$",
            ],
            "excepciones": [
                "actualizar_inventario_inicial.py",  # Importante para mantener
                "recalcular_stocks_facturas.py",  # Importante para mantener
                "generar_reporte_excel_inventario.py",  # Script principal
                "generar_reporte_auditoria.py",  # Script principal
                "comparar_reportes.py",  # Útil para verificaciones
                "app.py",  # Aplicación principal
            ],
            "descripcion": "Scripts duplicados, versiones antiguas y de debugging",
        },
        "archivos_office_temporales": {
            "patrones": [r"~\$.*\.xlsx$", r"~\$.*\.xls$", r"~\$.*\.docx$"],
            "descripcion": "Archivos temporales de Microsoft Office",
        },
        "logs_antiguos_extendido": {
            "patrones": [r".*\.log$", r".*\.txt$"],
            "edad_max_dias": 7,  # Más agresivo que los 30 días de Fase 1
            "excepciones": [
                "requirements.txt",
                "config.py",
                "app.py",
                ".gitignore",
                "README.md",
                r"reporte_.*\.txt$",  # Reportes generados recientemente
                r".*_respaldo.*\.txt$",
                r".*_backup.*\.txt$",
            ],
            "descripcion": "Logs y archivos de texto antiguos (>7 días)",
        },
        "documentacion_duplicada": {
            "patrones": [
                r".*DOCUMENTACION.*\.md$",
                r".*AUDITORIA.*\.md$",
                r".*README.*\.md$",
                r".*readme.*\.md$",
            ],
            "mantener_recientes": 2,  # Mantener solo los 2 más recientes
            "descripcion": "Archivos de documentación duplicados (mantener más recientes)",
        },
        "scripts_obsoletos": {
            "archivos": [
                # Scripts que ya no son necesarios después de las correcciones
                "corregir_prod008_final.py",
                "corregir_stock_prod096.py",
                "corregir_todos_lotes.py",
                "corregir_total_factura.py",
                "eliminar_movimiento_prod096.py",
                "investigar_prod008_final.py",
                "verificar_movimientos_prod096.py",
                "verificar_prod065.py",
                "verificar_oc909.py",
                "verificar_factura_oc909.py",
                "corregir_factura_oc909.py",
                "recalcular_stock_oc909.py",
                "limpiar_oc909.py",
                # Scripts de análisis específicos ya completados
                "analisis_entradas_prod065.py",
                "analisis_prod065_detallado.py",
                "investigar_estructura_costos.py",
                "investigar_fuentes_costo.py",
                "investigar_lotes_costos.py",
                "investigar_costos_null.py",
                "investigar_costos_null_v2.py",
                "investigar_discrepancia.py",
                "investigar_discrepancia_v2.py",
                "investigar_fibra_v2.py",
                "investigar_fibra_verde.py",
                "investigar_negativos.py",
                "investigar_negativos2.py",
                "investigar_prod003.py",
                "investigar_req15_req22.py",
                "leer_reporte_auditoria.py",
            ],
            "descripcion": "Scripts obsoletos de correcciones ya aplicadas",
        },
        "archivos_configuracion_duplicados": {
            "patrones": [
                r".*\.env\.example$",
                r".*\.env\.production\.example$",
                r".*config.*\.bak$",
                r".*config.*\.old$",
            ],
            "descripcion": "Archivos de configuración duplicados o antiguos",
        },
    }

    candidatos_fase2 = {}
    estadisticas_fase2 = {
        "total_archivos_analizados": 0,
        "candidatos_por_categoria": {},
    }

    # Recorrer todos los archivos
    for root, dirs, files in os.walk("."):
        # Excluir directorios del sistema y respaldos
        dirs[:] = [
            d
            for d in dirs
            if not d.startswith(".")
            and d not in [".git", "respaldos", "__pycache__", "node_modules"]
        ]

        for file in files:
            filepath = os.path.join(root, file)
            estadisticas_fase2["total_archivos_analizados"] += 1

            try:
                stat = os.stat(filepath)
                tamano = stat.st_size
                fecha_mod = datetime.fromtimestamp(stat.st_mtime)
                edad_dias = (datetime.now() - fecha_mod).days

                # Analizar cada categoría de Fase 2
                for categoria, config in categorias_fase2.items():
                    candidato = analizar_candidato_fase2(
                        filepath, file, categoria, config, tamano, fecha_mod, edad_dias
                    )

                    if candidato:
                        if categoria not in candidatos_fase2:
                            candidatos_fase2[categoria] = []
                        candidatos_fase2[categoria].append(candidato)

                        if (
                            categoria
                            not in estadisticas_fase2["candidatos_por_categoria"]
                        ):
                            estadisticas_fase2["candidatos_por_categoria"][
                                categoria
                            ] = 0
                        estadisticas_fase2["candidatos_por_categoria"][categoria] += 1

            except (OSError, PermissionError) as e:
                print(f"⚠️  Error accediendo a {filepath}: {e}")

    # Mostrar resultados de Fase 2
    mostrar_resultados_fase2(estadisticas_fase2, candidatos_fase2)

    # Generar reporte detallado de Fase 2
    generar_reporte_fase2(estadisticas_fase2, candidatos_fase2)


def analizar_candidato_fase2(
    filepath, filename, categoria, config, tamano, fecha_mod, edad_dias
):
    """Analizar si un archivo es candidato para Fase 2"""

    # Scripts duplicados y versiones
    if categoria == "scripts_duplicados":
        if filename in config["excepciones"]:
            return None

        for patron in config["patrones"]:
            if re.match(patron, filename, re.IGNORECASE):
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": categoria,
                    "razon": f"Coincide con patrón: {patron}",
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }

    # Archivos temporales de Office
    elif categoria == "archivos_office_temporales":
        for patron in config["patrones"]:
            if re.match(patron, filename, re.IGNORECASE):
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": categoria,
                    "razon": "Archivo temporal de Microsoft Office",
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }

    # Logs antiguos extendido
    elif categoria == "logs_antiguos_extendido":
        if any(
            re.match(patron, filename, re.IGNORECASE) for patron in config["patrones"]
        ):
            # Verificar excepciones
            es_excepcion = False
            for excepcion in config["excepciones"]:
                if re.match(excepcion, filename, re.IGNORECASE):
                    es_excepcion = True
                    break

            if not es_excepcion and edad_dias > config["edad_max_dias"]:
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": categoria,
                    "razon": f'Archivo de texto antiguo ({edad_dias} días > {config["edad_max_dias"]} días)',
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }

    # Scripts obsoletos específicos
    elif categoria == "scripts_obsoletos":
        if filename in config["archivos"]:
            return {
                "ruta": filepath,
                "nombre": filename,
                "categoria": categoria,
                "razon": "Script obsoleto de correcciones ya aplicadas",
                "tamano": tamano,
                "fecha": fecha_mod,
                "edad_dias": edad_dias,
            }

    # Documentación duplicada
    elif categoria == "documentacion_duplicada":
        for patron in config["patrones"]:
            if re.match(patron, filename, re.IGNORECASE):
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": categoria,
                    "razon": "Archivo de documentación (se mantendrán los más recientes)",
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }

    # Configuración duplicada
    elif categoria == "archivos_configuracion_duplicados":
        for patron in config["patrones"]:
            if re.match(patron, filename, re.IGNORECASE):
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": categoria,
                    "razon": "Archivo de configuración duplicado o antiguo",
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }

    return None


def mostrar_resultados_fase2(estadisticas, candidatos):
    """Mostrar resultados del análisis de Fase 2"""

    print("\n📊 ESTADÍSTICAS FASE 2:")
    print(
        f"   Total archivos analizados: {estadisticas['total_archivos_analizados']:,}"
    )

    print("\n🗑️  CANDIDATOS FASE 2 A ELIMINACIÓN:")
    total_candidatos_fase2 = 0
    espacio_liberable_fase2 = 0

    for categoria, archivos in candidatos.items():
        config_desc = {
            "scripts_duplicados": "Scripts duplicados/versiones/debugging",
            "archivos_office_temporales": "Archivos temporales Office",
            "logs_antiguos_extendido": "Logs antiguos (>7 días)",
            "scripts_obsoletos": "Scripts obsoletos ya aplicados",
            "documentacion_duplicada": "Documentación duplicada",
            "archivos_configuracion_duplicados": "Configuración duplicada",
        }

        print(f"\n   {categoria.upper().replace('_', ' ')} ({len(archivos)} archivos):")
        print(f"   {config_desc.get(categoria, categoria)}")

        for archivo in archivos[:3]:  # Mostrar solo primeros 3
            print(
                f"      📄 {archivo['nombre']} ({archivo['tamano']/1024:.1f} KB, {archivo['edad_dias']} días)"
            )
        if len(archivos) > 3:
            print(f"      ... y {len(archivos) - 3} más")

        total_candidatos_fase2 += len(archivos)
        espacio_liberable_fase2 += sum(a["tamano"] for a in archivos)

    print("\n🎯 RESUMEN FASE 2:")
    print(f"   Candidatos identificados: {total_candidatos_fase2}")
    print(f"   Espacio liberable: {espacio_liberable_fase2/1024/1024:.1f} MB")
    print(f"   Espacio liberable: {espacio_liberable_fase2/1024/1024/1024:.1f} GB")


def generar_reporte_fase2(estadisticas, candidatos):
    """Generar reporte detallado de Fase 2"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_reporte = f"reporte_limpieza_fase2_{timestamp}.txt"

    with open(nombre_reporte, "w", encoding="utf-8") as f:
        f.write("REPORTE DETALLADO DE LIMPIEZA - FASE 2\n")
        f.write("=" * 50 + "\n\n")
        f.write(
            f"Fecha de análisis: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        )

        f.write("ESTADÍSTICAS:\n")
        f.write(
            f"- Total archivos analizados: {estadisticas['total_archivos_analizados']:,}\n"
        )
        f.write(
            f"- Categorías analizadas: {len(estadisticas['candidatos_por_categoria'])}\n\n"
        )

        f.write("CANDIDATOS DETALLADOS POR CATEGORÍA:\n")
        f.write("=" * 50 + "\n\n")

        for categoria, archivos in candidatos.items():
            f.write(
                f"{categoria.upper().replace('_', ' ')} ({len(archivos)} archivos):\n"
            )
            f.write("-" * 50 + "\n")

            for archivo in sorted(archivos, key=lambda x: x["tamano"], reverse=True):
                f.write(f"📁 {archivo['ruta']}\n")
                f.write(f"   Nombre: {archivo['nombre']}\n")
                f.write(f"   Razón: {archivo['razon']}\n")
                f.write(".1f")
                f.write(f"   Edad: {archivo['edad_dias']} días\n")
                f.write("\n")

            f.write("\n")

    print(f"\n📄 Reporte detallado generado: {nombre_reporte}")


if __name__ == "__main__":
    analizar_fase2_limpieza()
