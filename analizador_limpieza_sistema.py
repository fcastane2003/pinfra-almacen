#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ANALIZADOR DE ARCHIVOS PARA LIMPIEZA DEL SISTEMA
Identifica archivos temporales, obsoletos y candidatos a eliminación
"""

import os
import glob
import time
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3


def analizar_archivos_para_limpieza():
    """Analizar todos los archivos y clasificarlos para limpieza"""

    print("🧹 ANALIZANDO ARCHIVOS PARA LIMPIEZA DEL SISTEMA")
    print("=" * 60)

    # Categorías de archivos a analizar
    categorias = {
        "temporales": {
            "extensiones": [
                "*.tmp",
                "*.temp",
                "*.bak",
                "*.swp",
                "*.pyc",
                "__pycache__",
            ],
            "descripcion": "Archivos temporales y cache de Python",
        },
        "logs_antiguos": {
            "extensiones": ["*.log", "*.txt"],
            "descripcion": "Archivos de log antiguos (>30 días)",
            "dias_max": 30,
        },
        "respaldos_antiguos": {
            "patrones": ["backup_*", "respaldos/RESPALDO_COMPLETO_*"],
            "descripcion": "Respaldos antiguos (mantener solo últimos 5)",
            "mantener": 5,
        },
        "scripts_duplicados": {
            "patrones": ["*copia*", "*copy*", "*backup*", "*old*", "*viejo*"],
            "descripcion": "Scripts duplicados o versiones antiguas",
        },
        "archivos_grandes": {
            "tamano_min": 50 * 1024 * 1024,  # 50MB
            "descripcion": "Archivos muy grandes (>50MB)",
        },
        "archivos_sin_uso": {
            "extensiones": ["*.exe", "*.msi", "*.dmg", "*.iso"],
            "descripcion": "Instaladores y ejecutables no necesarios",
        },
    }

    candidatos_eliminacion = {}
    estadisticas = {
        "total_archivos": 0,
        "total_carpetas": 0,
        "espacio_total": 0,
        "archivos_por_tipo": {},
    }

    # Recorrer todos los archivos
    for root, dirs, files in os.walk("."):
        # Excluir directorios del sistema
        dirs[:] = [
            d
            for d in dirs
            if not d.startswith(".")
            and d not in [".git", "__pycache__", "node_modules"]
        ]

        estadisticas["total_carpetas"] += len(dirs)

        for file in files:
            filepath = os.path.join(root, file)
            estadisticas["total_archivos"] += 1

            try:
                stat = os.stat(filepath)
                tamano = stat.st_size
                fecha_mod = datetime.fromtimestamp(stat.st_mtime)
                edad_dias = (datetime.now() - fecha_mod).days

                estadisticas["espacio_total"] += tamano

                # Clasificar por extensión
                extension = Path(file).suffix.lower()
                if extension not in estadisticas["archivos_por_tipo"]:
                    estadisticas["archivos_por_tipo"][extension] = {
                        "cantidad": 0,
                        "tamano": 0,
                    }
                estadisticas["archivos_por_tipo"][extension]["cantidad"] += 1
                estadisticas["archivos_por_tipo"][extension]["tamano"] += tamano

                # Analizar candidatos a eliminación
                candidato = analizar_candidato(
                    filepath, file, extension, tamano, fecha_mod, edad_dias, categorias
                )

                if candidato:
                    categoria = candidato["categoria"]
                    if categoria not in candidatos_eliminacion:
                        candidatos_eliminacion[categoria] = []
                    candidatos_eliminacion[categoria].append(candidato)

            except (OSError, PermissionError) as e:
                print(f"⚠️  Error accediendo a {filepath}: {e}")

    # Mostrar resultados
    mostrar_resultados(estadisticas, candidatos_eliminacion)

    # Generar reporte detallado
    generar_reporte_detallado(estadisticas, candidatos_eliminacion)


def analizar_candidato(
    filepath, filename, extension, tamano, fecha_mod, edad_dias, categorias
):
    """Analizar si un archivo es candidato a eliminación"""

    # 1. Archivos temporales
    for ext in categorias["temporales"]["extensiones"]:
        if ext.startswith("*."):
            if filename.lower().endswith(ext[1:]):
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": "temporales",
                    "razon": f"Archivo temporal ({ext})",
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }
        elif ext == "__pycache__":
            if "__pycache__" in filepath:
                return {
                    "ruta": filepath,
                    "nombre": filename,
                    "categoria": "temporales",
                    "razon": "Directorio __pycache__",
                    "tamano": tamano,
                    "fecha": fecha_mod,
                    "edad_dias": edad_dias,
                }

    # 2. Logs antiguos
    if (
        extension in [".log", ".txt"]
        and edad_dias > categorias["logs_antiguos"]["dias_max"]
    ):
        # Solo logs, no archivos importantes como config.py, app.py, etc.
        if not any(
            keyword in filename.lower()
            for keyword in ["config", "app", "requirements", "readme", "licence"]
        ):
            return {
                "ruta": filepath,
                "nombre": filename,
                "categoria": "logs_antiguos",
                "razon": f"Log antiguo ({edad_dias} días)",
                "tamano": tamano,
                "fecha": fecha_mod,
                "edad_dias": edad_dias,
            }

    # 3. Respaldos antiguos
    if any(pattern in filename.lower() for pattern in ["backup_", "respaldo_completo"]):
        return {
            "ruta": filepath,
            "nombre": filename,
            "categoria": "respaldos_antiguos",
            "razon": "Respaldo antiguo (se mantendrán solo los más recientes)",
            "tamano": tamano,
            "fecha": fecha_mod,
            "edad_dias": edad_dias,
        }

    # 4. Scripts duplicados o antiguos
    if any(
        pattern in filename.lower()
        for pattern in ["copia", "copy", "backup", "old", "viejo", "temp"]
    ):
        if extension == ".py":
            return {
                "ruta": filepath,
                "nombre": filename,
                "categoria": "scripts_duplicados",
                "razon": "Script duplicado o versión antigua",
                "tamano": tamano,
                "fecha": fecha_mod,
                "edad_dias": edad_dias,
            }

    # 5. Archivos muy grandes
    if tamano > categorias["archivos_grandes"]["tamano_min"]:
        return {
            "ruta": filepath,
            "nombre": filename,
            "categoria": "archivos_grandes",
            "razon": f"Archivo muy grande ({tamano/1024/1024:.1f} MB)",
            "tamano": tamano,
            "fecha": fecha_mod,
            "edad_dias": edad_dias,
        }

    # 6. Instaladores y ejecutables
    if extension in [".exe", ".msi", ".dmg", ".iso", ".deb", ".rpm"]:
        return {
            "ruta": filepath,
            "nombre": filename,
            "categoria": "archivos_sin_uso",
            "razon": f"Instalador/ejecutable ({extension})",
            "tamano": tamano,
            "fecha": fecha_mod,
            "edad_dias": edad_dias,
        }

    return None


def mostrar_resultados(estadisticas, candidatos):
    """Mostrar resultados del análisis"""

    print("\n📊 ESTADÍSTICAS GENERALES:")
    print(f"   Total archivos: {estadisticas['total_archivos']:,}")
    print(f"   Total carpetas: {estadisticas['total_carpetas']:,}")
    print(".1f")
    print("\n📁 ARCHIVOS POR TIPO:")
    for ext, data in sorted(
        estadisticas["archivos_por_tipo"].items(),
        key=lambda x: x[1]["tamano"],
        reverse=True,
    ):
        print("6")

    print("\n🗑️  CANDIDATOS A ELIMINACIÓN:")
    total_candidatos = 0
    espacio_liberable = 0

    for categoria, archivos in candidatos.items():
        print(f"\n   {categoria.upper()}: {len(archivos)} archivos")
        for archivo in archivos[:5]:  # Mostrar solo primeros 5
            print("8")
        if len(archivos) > 5:
            print(f"      ... y {len(archivos) - 5} más")

        total_candidatos += len(archivos)
        espacio_liberable += sum(a["tamano"] for a in archivos)

    print("\n🎯 RESUMEN DE LIMPIEZA:")
    print(f"   Candidatos totales: {total_candidatos}")
    print(".1f")
    print(".1f")


def generar_reporte_detallado(estadisticas, candidatos):
    """Generar reporte detallado en archivo"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_reporte = f"reporte_limpieza_sistema_{timestamp}.txt"

    with open(nombre_reporte, "w", encoding="utf-8") as f:
        f.write("REPORTE DETALLADO DE LIMPIEZA DEL SISTEMA\n")
        f.write("=" * 50 + "\n\n")
        f.write(
            f"Fecha de análisis: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        )

        f.write("ESTADÍSTICAS GENERALES:\n")
        f.write(f"- Total archivos: {estadisticas['total_archivos']:,}\n")
        f.write(f"- Total carpetas: {estadisticas['total_carpetas']:,}\n")
        f.write(".1f")
        f.write("\nARCHIVOS POR TIPO:\n")
        for ext, data in sorted(
            estadisticas["archivos_por_tipo"].items(),
            key=lambda x: x[1]["tamano"],
            reverse=True,
        ):
            f.write("6")

        f.write("\n\nCANDIDATOS DETALLADOS A ELIMINACIÓN:\n")
        f.write("=" * 50 + "\n\n")

        for categoria, archivos in candidatos.items():
            f.write(f"{categoria.upper()} ({len(archivos)} archivos):\n")
            f.write("-" * 40 + "\n")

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
    analizar_archivos_para_limpieza()
