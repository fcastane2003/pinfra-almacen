#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LIMPIADOR DE SISTEMA - FASE 1
Elimina archivos temporales, obsoletos y basura identificados en el análisis
"""

import os
import shutil
from pathlib import Path
from datetime import datetime


def limpiar_sistema_fase1():
    """Primera fase de limpieza del sistema"""

    print("🧹 FASE 1: LIMPIEZA DE ARCHIVOS TEMPORALES Y OBSOLETOS")
    print("=" * 60)

    # Categorías de archivos a eliminar
    archivos_a_eliminar = {
        "respaldos_antiguos": [
            # Respaldos antiguos de base de datos
            "instance/almacen_pinfra_BACKUP_LEGACY_20260204_090151.db",
            "instance/almacen_pinfra_RESPALDO_COMPLETO_20260204_093107.db",
            # Respaldos antiguos en archivos sueltos
            "backup_correccion_costos_20260208_001453.json",
            "backup_correccion_fibra_verde_20260207_204415.txt",
            "backup_correccion_global_20260207_160737.txt",
            "backup_correccion_prod008_final.txt",
            "backup_cantidad_entregada_20260207_153712.txt",
            "backup_exceso_salidas_20260207_160934.txt",
            # Scripts antiguos de respaldo
            "scripts/respaldo_completo.py",
            "respaldo_completo_sistema.py",
        ],
        "archivos_sin_uso": [
            # Ejecutables de SQLite no necesarios
            "sqlite/sqlite3_analyzer.exe",
            "sqlite/sqlite3.exe",
            "sqlite/sqldiff.exe",
            "sqlite/sqlite3_rsync.exe",
        ],
        "archivos_temporales": [
            # Archivos temporales que se puedan encontrar
            "analisis_completo_archivos.txt",
        ],
    }

    estadisticas_limpieza = {
        "archivos_eliminados": 0,
        "espacio_liberado": 0,
        "errores": [],
    }

    # Procesar cada categoría
    for categoria, archivos in archivos_a_eliminar.items():
        print(f"\n🗑️  Eliminando {categoria.upper().replace('_', ' ')}:")

        for archivo in archivos:
            ruta_completa = os.path.join(".", archivo)

            if os.path.exists(ruta_completa):
                try:
                    # Obtener tamaño antes de eliminar
                    if os.path.isfile(ruta_completa):
                        tamano = os.path.getsize(ruta_completa)
                        os.remove(ruta_completa)
                        estadisticas_limpieza["archivos_eliminados"] += 1
                        estadisticas_limpieza["espacio_liberado"] += tamano
                        print(f"   ✅ Eliminado: {archivo}")
                    else:
                        # Es un directorio
                        tamano = sum(
                            os.path.getsize(os.path.join(dirpath, filename))
                            for dirpath, dirnames, filenames in os.walk(ruta_completa)
                            for filename in filenames
                        )
                        shutil.rmtree(ruta_completa)
                        estadisticas_limpieza["archivos_eliminados"] += 1
                        estadisticas_limpieza["espacio_liberado"] += tamano
                        print(f"   ✅ Eliminado directorio: {archivo}")

                except Exception as e:
                    error_msg = f"Error eliminando {archivo}: {str(e)}"
                    estadisticas_limpieza["errores"].append(error_msg)
                    print(f"   ❌ {error_msg}")
            else:
                print(f"   ⚠️  No encontrado: {archivo}")

    # Limpiar directorios __pycache__
    print("\n🧹 Eliminando directorios __pycache__:")
    for root, dirs, files in os.walk("."):
        for dir_name in dirs:
            if dir_name == "__pycache__":
                pycache_path = os.path.join(root, dir_name)
                try:
                    tamano = sum(
                        os.path.getsize(os.path.join(dirpath, filename))
                        for dirpath, dirnames, filenames in os.walk(pycache_path)
                        for filename in filenames
                    )
                    shutil.rmtree(pycache_path)
                    estadisticas_limpieza["archivos_eliminados"] += 1
                    estadisticas_limpieza["espacio_liberado"] += tamano
                    print(f"   ✅ Eliminado: {pycache_path}")
                except Exception as e:
                    error_msg = f"Error eliminando {pycache_path}: {str(e)}"
                    estadisticas_limpieza["errores"].append(error_msg)
                    print(f"   ❌ {error_msg}")

    # Limpiar archivos .pyc sueltos
    print("\n🧹 Eliminando archivos .pyc:")
    archivos_pyc = []
    for root, dirs, files in os.walk("."):
        for file in files:
            if file.endswith(".pyc"):
                ruta_completa = os.path.join(root, file)
                archivos_pyc.append(ruta_completa)

    for archivo in archivos_pyc:
        try:
            tamano = os.path.getsize(archivo)
            os.remove(archivo)
            estadisticas_limpieza["archivos_eliminados"] += 1
            estadisticas_limpieza["espacio_liberado"] += tamano
            print(f"   ✅ Eliminado: {archivo}")
        except Exception as e:
            error_msg = f"Error eliminando {archivo}: {str(e)}"
            estadisticas_limpieza["errores"].append(error_msg)
            print(f"   ❌ {error_msg}")

    # Mostrar resumen final
    mostrar_resumen_limpieza(estadisticas_limpieza)

    # Generar reporte de limpieza
    generar_reporte_limpieza(estadisticas_limpieza)


def mostrar_resumen_limpieza(estadisticas):
    """Mostrar resumen de la limpieza realizada"""

    print("\n🎯 RESUMEN DE LIMPIEZA - FASE 1:")
    print(f"   ✅ Archivos eliminados: {estadisticas['archivos_eliminados']}")
    print(".1f")

    if estadisticas["errores"]:
        print(f"   ❌ Errores encontrados: {len(estadisticas['errores'])}")
        for error in estadisticas["errores"][:3]:  # Mostrar solo primeros 3 errores
            print(f"      - {error}")
        if len(estadisticas["errores"]) > 3:
            print(f"      ... y {len(estadisticas['errores']) - 3} más")

    print("\n✅ FASE 1 COMPLETADA")
    print("   El sistema está más limpio y organizado")


def generar_reporte_limpieza(estadisticas):
    """Generar reporte de limpieza realizada"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_reporte = f"reporte_limpieza_fase1_{timestamp}.txt"

    with open(nombre_reporte, "w", encoding="utf-8") as f:
        f.write("REPORTE DE LIMPIEZA - FASE 1\n")
        f.write("=" * 40 + "\n\n")
        f.write(
            f"Fecha de limpieza: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        )

        f.write("RESULTADOS:\n")
        f.write(f"- Archivos eliminados: {estadisticas['archivos_eliminados']}\n")
        f.write(".1f")
        f.write("\nERRORES ENCONTRADOS:\n")
        if estadisticas["errores"]:
            for error in estadisticas["errores"]:
                f.write(f"- {error}\n")
        else:
            f.write("Ninguno\n")

        f.write("\nARCHIVOS ELIMINADOS:\n")
        f.write("- Respaldos antiguos y archivos backup\n")
        f.write("- Ejecutables de SQLite no necesarios\n")
        f.write("- Directorios __pycache__\n")
        f.write("- Archivos .pyc sueltos\n")
        f.write("- Archivos temporales de análisis\n")

    print(f"\n📄 Reporte generado: {nombre_reporte}")


if __name__ == "__main__":
    # Confirmación antes de proceder
    print("⚠️  ATENCIÓN: Esta operación eliminará archivos permanentemente.")
    print("   Se recomienda tener un respaldo completo antes de continuar.")
    respuesta = input("\n¿Desea continuar con la limpieza? (si/no): ").lower().strip()

    if respuesta in ["si", "sí", "yes", "y"]:
        limpiar_sistema_fase1()
    else:
        print("❌ Limpieza cancelada por el usuario.")
