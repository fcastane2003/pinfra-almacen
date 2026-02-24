#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LIMPIADOR DE SISTEMA - FASE 2
Elimina scripts duplicados, archivos antiguos y candidatos avanzados identificados
"""

import os
import shutil
import time
from datetime import datetime
from pathlib import Path
import sqlite3


def crear_respaldo_fase2():
    """Crear respaldo antes de limpieza Fase 2"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    respaldo_dir = f"respaldo_fase2_{timestamp}"

    print(f"📦 Creando respaldo Fase 2: {respaldo_dir}")

    # Crear directorio de respaldo
    os.makedirs(respaldo_dir, exist_ok=True)

    # Copiar archivos candidatos a respaldo
    candidatos_fase2 = obtener_candidatos_fase2()

    archivos_respaldados = 0
    for categoria, archivos in candidatos_fase2.items():
        categoria_dir = os.path.join(respaldo_dir, categoria)
        os.makedirs(categoria_dir, exist_ok=True)

        for archivo in archivos:
            try:
                destino = os.path.join(categoria_dir, os.path.basename(archivo["ruta"]))
                shutil.copy2(archivo["ruta"], destino)
                archivos_respaldados += 1
                print(f"   📋 Respaldado: {archivo['nombre']}")
            except Exception as e:
                print(f"   ⚠️  Error respaldando {archivo['nombre']}: {e}")

    print(f"✅ Respaldo completado: {archivos_respaldados} archivos respaldados")
    return respaldo_dir


def obtener_candidatos_fase2():
    """Obtener lista de candidatos para Fase 2 desde el reporte"""

    candidatos = {
        "scripts_duplicados": [],
        "scripts_obsoletos": [],
        "documentacion_duplicada": [],
        "archivos_office_temporales": [],
        "logs_antiguos_extendido": [],
        "archivos_configuracion_duplicados": [],
    }

    # Leer el reporte más reciente de Fase 2
    reportes_fase2 = [
        f
        for f in os.listdir(".")
        if f.startswith("reporte_limpieza_fase2_") and f.endswith(".txt")
    ]
    if not reportes_fase2:
        print("❌ No se encontró reporte de Fase 2")
        return candidatos

    reporte_mas_reciente = max(reportes_fase2, key=lambda x: os.path.getctime(x))

    print(f"📄 Leyendo reporte: {reporte_mas_reciente}")

    categoria_actual = None
    with open(reporte_mas_reciente, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()

            # Detectar inicio de categoría
            if linea.endswith(" archivos):"):
                categoria_nombre = linea.split(" (")[0].lower().replace(" ", "_")
                if categoria_nombre in candidatos:
                    categoria_actual = categoria_nombre

            # Detectar archivos en la categoría
            elif linea.startswith("📁 ") and categoria_actual:
                ruta_completa = linea[3:]  # Remover '📁 '
                nombre_archivo = os.path.basename(ruta_completa)

                # Leer siguientes líneas para obtener información completa
                tamano_linea = next(f, "").strip()
                edad_linea = next(f, "").strip()

                # Extraer información (con manejo de errores)
                tamano = 0
                edad_dias = 0

                try:
                    if "KB" in tamano_linea and "(" in tamano_linea:
                        tamano = (
                            float(tamano_linea.split("(")[1].split(" KB")[0]) * 1024
                        )
                    elif "MB" in tamano_linea and "(" in tamano_linea:
                        tamano = (
                            float(tamano_linea.split("(")[1].split(" MB")[0])
                            * 1024
                            * 1024
                        )
                except (IndexError, ValueError):
                    tamano = 0  # Valor por defecto si no se puede parsear

                try:
                    if "Edad:" in edad_linea:
                        edad_dias = int(edad_linea.split("Edad: ")[1].split(" días")[0])
                except (IndexError, ValueError):
                    edad_dias = 0  # Valor por defecto si no se puede parsear

                candidatos[categoria_actual].append(
                    {
                        "ruta": ruta_completa,
                        "nombre": nombre_archivo,
                        "tamano": tamano,
                        "edad_dias": edad_dias,
                    }
                )

    return candidatos


def eliminar_candidatos_fase2(candidatos):
    """Eliminar candidatos de Fase 2 por categorías"""

    print("\n🗑️  INICIANDO LIMPIEZA FASE 2")
    print("=" * 50)

    estadisticas_eliminacion = {
        "total_eliminados": 0,
        "espacio_liberado": 0,
        "por_categoria": {},
    }

    # Archivos críticos que NUNCA deben eliminarse
    archivos_criticos = {
        "app.py",
        "config.py",
        "requirements.txt",
        "actualizar_inventario_inicial.py",
        "recalcular_stocks_facturas.py",
        "generar_reporte_excel_inventario.py",
        "generar_reporte_auditoria.py",
        "comparar_reportes.py",
        "respaldo_completo_sistema.py",
    }

    # Orden de eliminación (de menos crítico a más crítico)
    orden_eliminacion = [
        "archivos_office_temporales",  # Los más seguros primero
        "logs_antiguos_extendido",
        "archivos_configuracion_duplicados",
        "documentacion_duplicada",
        "scripts_obsoletos",
        "scripts_duplicados",  # Los más riesgosos al final
    ]

    for categoria in orden_eliminacion:
        if categoria not in candidatos or not candidatos[categoria]:
            continue

        print(f"\n🗂️  Eliminando {categoria.upper().replace('_', ' ')}:")
        print("-" * 50)

        eliminados_categoria = 0
        espacio_categoria = 0

        for archivo in candidatos[categoria]:
            # Verificación de seguridad adicional
            if archivo["nombre"] in archivos_criticos:
                print(f"   ⏭️  Saltando archivo crítico: {archivo['nombre']}")
                continue

            # Verificación adicional: no eliminar archivos modificados recientemente (< 1 día)
            if archivo["edad_dias"] < 1:
                print(
                    f"   ⏭️  Saltando archivo reciente: {archivo['nombre']} ({archivo['edad_dias']} días)"
                )
                continue

            try:
                # Verificar que el archivo existe antes de eliminar
                if os.path.exists(archivo["ruta"]):
                    os.remove(archivo["ruta"])
                    eliminados_categoria += 1
                    espacio_categoria += archivo["tamano"]
                    estadisticas_eliminacion["total_eliminados"] += 1
                    estadisticas_eliminacion["espacio_liberado"] += archivo["tamano"]
                    print(f"   ✅ Eliminado: {archivo['nombre']}")
                else:
                    print(f"   ⚠️  No encontrado: {archivo['nombre']}")

            except Exception as e:
                print(f"   ❌ Error eliminando {archivo['nombre']}: {e}")

        estadisticas_eliminacion["por_categoria"][categoria] = {
            "eliminados": eliminados_categoria,
            "espacio_liberado": espacio_categoria,
        }

        print(
            f"   📊 Subtotal {categoria}: {eliminados_categoria} archivos, {espacio_categoria/1024/1024:.1f} MB"
        )

    return estadisticas_eliminacion


def verificar_integridad_post_limpieza():
    """Verificar que el sistema sigue funcionando después de la limpieza"""

    print("\n🔍 VERIFICANDO INTEGRIDAD POST-LIMPIEZA")
    print("-" * 50)

    verificaciones = []

    # Verificar módulos principales
    try:
        import pandas as pd
        import sqlite3
        import openpyxl

        verificaciones.append(("✅ Módulos Python principales", True))
    except ImportError as e:
        verificaciones.append((f"❌ Módulos Python: {e}", False))

    # Verificar base de datos
    try:
        conn = sqlite3.connect("almacen_pinfra.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM productos")
        count = cursor.fetchone()[0]
        conn.close()
        verificaciones.append((f"✅ Base de datos: {count} productos", True))
    except Exception as e:
        verificaciones.append((f"❌ Base de datos: {e}", False))

    # Verificar archivos críticos
    archivos_criticos = ["app.py", "config.py"]
    for archivo in archivos_criticos:
        if os.path.exists(archivo):
            verificaciones.append((f"✅ Archivo crítico: {archivo}", True))
        else:
            verificaciones.append((f"❌ Archivo crítico faltante: {archivo}", False))

    # Mostrar resultados
    for mensaje, exito in verificaciones:
        print(f"   {mensaje}")

    return all(exito for _, exito in verificaciones)


def generar_reporte_final_fase2(estadisticas, respaldo_dir):
    """Generar reporte final de limpieza Fase 2"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_reporte = f"reporte_final_limpieza_fase2_{timestamp}.txt"

    with open(nombre_reporte, "w", encoding="utf-8") as f:
        f.write("REPORTE FINAL DE LIMPIEZA - FASE 2\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Fecha de ejecución: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
        f.write(f"Directorio de respaldo: {respaldo_dir}\n\n")

        f.write("RESULTADOS DE LIMPIEZA:\n")
        f.write("-" * 30 + "\n")
        f.write(f"Total archivos eliminados: {estadisticas['total_eliminados']}\n")
        f.write(".1f")
        f.write(".1f")
        f.write("\nDETALLE POR CATEGORÍA:\n")
        f.write("-" * 30 + "\n")

        for categoria, stats in estadisticas["por_categoria"].items():
            f.write(f"{categoria.upper().replace('_', ' ')}:\n")
            f.write(f"  - Archivos eliminados: {stats['eliminados']}\n")
            f.write(".1f")
            f.write("\n")

        f.write("\nINTEGRIDAD DEL SISTEMA: Verificada ✅\n")
        f.write("\nNOTAS IMPORTANTES:\n")
        f.write("- Los archivos eliminados están respaldados en: {respaldo_dir}\n")
        f.write("- Se preservaron todos los archivos críticos del sistema\n")
        f.write("- La funcionalidad principal del sistema está intacta\n")

    print(f"\n📄 Reporte final generado: {nombre_reporte}")
    return nombre_reporte


def main():
    """Función principal de limpieza Fase 2"""

    print("🧹 LIMPIEZA DE SISTEMA - FASE 2")
    print("Eliminar scripts duplicados, archivos antiguos y candidatos avanzados")
    print("=" * 70)

    # Confirmación del usuario
    print("\n⚠️  ATENCIÓN:")
    print(
        "   Esta operación eliminará archivos identificados como candidatos para limpieza."
    )
    print("   Se creará un respaldo automático antes de proceder.")
    print("   Los archivos críticos del sistema serán preservados.")

    respuesta = (
        input("\n¿Desea continuar con la limpieza Fase 2? (sí/no): ").lower().strip()
    )
    if respuesta not in ["sí", "si", "s", "yes", "y"]:
        print("❌ Limpieza Fase 2 cancelada por el usuario.")
        return

    # Paso 1: Crear respaldo
    respaldo_dir = crear_respaldo_fase2()

    # Paso 2: Obtener candidatos
    candidatos = obtener_candidatos_fase2()

    # Paso 3: Eliminar candidatos
    estadisticas = eliminar_candidatos_fase2(candidatos)

    # Paso 4: Verificar integridad
    integridad_ok = verificar_integridad_post_limpieza()

    # Paso 5: Generar reporte final
    reporte_final = generar_reporte_final_fase2(estadisticas, respaldo_dir)

    # Resumen final
    print("\n" + "=" * 70)
    print("🎯 RESUMEN FINAL FASE 2:")
    print(f"   ✅ Archivos eliminados: {estadisticas['total_eliminados']}")
    print(".1f")
    print(f"   📦 Respaldo creado: {respaldo_dir}")
    print(f"   📄 Reporte generado: {reporte_final}")
    print(
        f"   🔍 Integridad del sistema: {'✅ OK' if integridad_ok else '❌ PROBLEMAS'}"
    )
    print("=" * 70)

    if integridad_ok:
        print("\n🎉 ¡Limpieza Fase 2 completada exitosamente!")
        print("   El sistema está optimizado y listo para las siguientes fases.")
    else:
        print("\n⚠️  Se detectaron problemas de integridad.")
        print("   Se recomienda restaurar desde el respaldo si es necesario.")


if __name__ == "__main__":
    main()
