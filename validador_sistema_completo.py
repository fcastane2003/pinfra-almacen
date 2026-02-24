#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VALIDACIÓN INTEGRAL DEL SISTEMA ALMACEN-PINFRA
Verificación completa de todos los módulos y funcionalidades después de la limpieza
"""

import os
import sys
import sqlite3
import pandas as pd
from datetime import datetime
import traceback


def validar_sistema_completo():
    """Validación integral de todos los componentes del sistema"""

    print("VALIDACION INTEGRAL DEL SISTEMA ALMACEN-PINFRA")
    print("=" * 70)
    print(f"Fecha de validación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("=" * 70)

    resultados = {
        "modulos_python": validar_modulos_python(),
        "base_datos": validar_base_datos(),
        "archivos_criticos": validar_archivos_criticos(),
        "funcionalidad_app": validar_funcionalidad_app(),
        "reportes": validar_reportes(),
        "integridad_datos": validar_integridad_datos(),
    }

    # Mostrar resultados detallados
    mostrar_resultados_validacion(resultados)

    # Generar reporte final
    generar_reporte_validacion(resultados)

    return resultados


def validar_modulos_python():
    """Validar módulos Python principales"""

    print("\nVALIDANDO MODULOS PYTHON")
    print("-" * 40)

    modulos = [
        ("pandas", "pd"),
        ("sqlite3", "sqlite3"),
        ("openpyxl", "openpyxl"),
        ("xlsxwriter", "xlsxwriter"),
        ("flask", "Flask"),
        ("werkzeug", "werkzeug"),
        ("jinja2", "jinja2"),
    ]

    resultados_modulos = {}

    for nombre_modulo, import_name in modulos:
        try:
            if import_name == "pd":
                import pandas as pd

                version = pd.__version__
            elif import_name == "sqlite3":
                import sqlite3

                version = sqlite3.version
            elif import_name == "openpyxl":
                import openpyxl

                version = openpyxl.__version__
            elif import_name == "xlsxwriter":
                import xlsxwriter

                version = xlsxwriter.__version__
            elif import_name == "Flask":
                from flask import Flask

                version = Flask.__version__ if hasattr(Flask, "__version__") else "OK"
            elif import_name == "werkzeug":
                import werkzeug

                version = werkzeug.__version__
            elif import_name == "jinja2":
                import jinja2

                version = jinja2.__version__

            resultados_modulos[nombre_modulo] = {"estado": "OK", "version": version}
            print(f"   {nombre_modulo}: {version}")

        except ImportError as e:
            resultados_modulos[nombre_modulo] = {"estado": "FALTA", "error": str(e)}
            print(f"   {nombre_modulo}: Módulo faltante - {e}")
        except Exception as e:
            resultados_modulos[nombre_modulo] = {"estado": "ERROR", "error": str(e)}
            print(f"   {nombre_modulo}: Error - {e}")

    return resultados_modulos


def validar_base_datos():
    """Validar base de datos y sus componentes"""

    print("\nVALIDANDO BASE DE DATOS")
    print("-" * 40)

    resultados_bd = {}

    try:
        # Conectar a la base de datos
        conn = sqlite3.connect("almacen_pinfra.db")
        cursor = conn.cursor()

        # Verificar tablas principales
        tablas_esperadas = [
            "productos",
            "movimientos_inventario",
            "requisiciones",
            "ordenes_compra",
            "facturas",
            "usuarios",
            "roles",
            "lotes",
            "entregas",
            "auditoria",
        ]

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tablas_existentes = [row[0] for row in cursor.fetchall()]

        print(f"   Total tablas encontradas: {len(tablas_existentes)}")

        for tabla in tablas_esperadas:
            if tabla in tablas_existentes:
                # Contar registros
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
                    count = cursor.fetchone()[0]
                    resultados_bd[tabla] = {"estado": "OK", "registros": count}
                    print(f"   {tabla}: {count:,} registros")
                except Exception as e:
                    resultados_bd[tabla] = {"estado": "ERROR", "error": str(e)}
                    print(f"   {tabla}: Error al contar - {e}")
            else:
                resultados_bd[tabla] = {
                    "estado": "FALTA",
                    "error": "Tabla no existe",
                }
                print(f"   {tabla}: Tabla faltante")

        # Verificar integridad de productos
        if "productos" in tablas_existentes:
            cursor.execute("SELECT COUNT(*), SUM(stock_actual) FROM productos")
            total_productos, total_stock = cursor.fetchone()
            resultados_bd["productos_resumen"] = {
                "total_productos": total_productos,
                "total_stock": total_stock or 0,
            }
            print(
                f"   Resumen productos: {total_productos} productos, {total_stock:,.0f} unidades stock"
            )

        conn.close()

    except Exception as e:
        resultados_bd["conexion"] = {"estado": "❌ ERROR", "error": str(e)}
        print(f"   Error de conexion a BD: {e}")

    return resultados_bd


def validar_archivos_criticos():
    """Validar archivos críticos del sistema"""

    print("\nVALIDANDO ARCHIVOS CRITICOS")
    print("-" * 40)

    archivos_criticos = [
        ("app.py", "Aplicación principal Flask"),
        ("config.py", "Configuración del sistema"),
        ("requirements.txt", "Dependencias Python"),
        ("actualizar_inventario_inicial.py", "Gestión inventario inicial"),
        ("recalcular_stocks_facturas.py", "Recálculo de stocks"),
        ("generar_reporte_excel_inventario.py", "Reportes Excel"),
        ("generar_reporte_auditoria.py", "Reportes auditoría"),
        ("comparar_reportes.py", "Comparación reportes"),
        ("almacen_pinfra.db", "Base de datos SQLite"),
    ]

    resultados_archivos = {}

    for archivo, descripcion in archivos_criticos:
        if os.path.exists(archivo):
            try:
                stat = os.stat(archivo)
                tamano = stat.st_size
                fecha_mod = datetime.fromtimestamp(stat.st_mtime)
                edad_dias = (datetime.now() - fecha_mod).days

                resultados_archivos[archivo] = {
                    "estado": "OK",
                    "tamano": tamano,
                    "fecha_mod": fecha_mod,
                    "edad_dias": edad_dias,
                    "descripcion": descripcion,
                }
                print(f"   {archivo}: {tamano:,} bytes, {edad_dias} dias")
            except Exception as e:
                resultados_archivos[archivo] = {"estado": "ERROR", "error": str(e)}
                print(f"   {archivo}: Error al verificar - {e}")
        else:
            resultados_archivos[archivo] = {
                "estado": "FALTA",
                "descripcion": descripcion,
            }
            print(f"   {archivo}: Archivo faltante - {descripcion}")

    return resultados_archivos


def validar_funcionalidad_app():
    """Validar funcionalidad básica de la aplicación"""

    print("\nVALIDANDO FUNCIONALIDAD DE LA APP")
    print("-" * 40)

    resultados_app = {}

    try:
        # Importar la aplicación
        sys.path.insert(0, os.getcwd())
        from app import app

        resultados_app["import_app"] = {
            "estado": "OK",
            "mensaje": "App importada correctamente",
        }
        print("   Importacion de app.py: OK")

        # Verificar rutas registradas
        with app.app_context():
            rutas = []
            for rule in app.url_map.iter_rules():
                if rule.endpoint != "static":
                    rutas.append(
                        {
                            "ruta": rule.rule,
                            "metodos": list(rule.methods),
                            "endpoint": rule.endpoint,
                        }
                    )

            resultados_app["rutas"] = {
                "estado": "OK",
                "total_rutas": len(rutas),
                "rutas": rutas[:5],  # Primeras 5 para mostrar
            }
            print(f"   Rutas registradas: {len(rutas)} rutas encontradas")

            # Verificar rutas críticas
            rutas_criticas = ["/inventario", "/requisiciones", "/reportes"]
            rutas_encontradas = [r["ruta"] for r in rutas]

            for ruta_critica in rutas_criticas:
                encontrada = any(ruta_critica in ruta for ruta in rutas_encontradas)
                if encontrada:
                    print(f"   Ruta critica '{ruta_critica}': Encontrada")
                else:
                    print(f"   Ruta critica '{ruta_critica}': No encontrada")

    except ImportError as e:
        resultados_app["import_app"] = {
            "estado": "ERROR",
            "error": f"Error importando app: {e}",
        }
        print(f"   Importacion de app.py: {e}")
    except Exception as e:
        resultados_app["import_app"] = {"estado": "ERROR", "error": str(e)}
        print(f"   Error en funcionalidad app: {e}")

    return resultados_app


def validar_reportes():
    """Validar funcionalidad de reportes"""

    print("\nVALIDANDO FUNCIONALIDAD DE REPORTES")
    print("-" * 40)

    resultados_reportes = {}

    # Verificar scripts de reportes
    scripts_reportes = [
        "generar_reporte_excel_inventario.py",
        "generar_reporte_auditoria.py",
        "comparar_reportes.py",
    ]

    for script in scripts_reportes:
        if os.path.exists(script):
            try:
                # Verificar sintaxis del script
                with open(script, "r", encoding="utf-8") as f:
                    contenido = f.read()

                compile(contenido, script, "exec")
                resultados_reportes[script] = {
                    "estado": "OK",
                    "mensaje": "Sintaxis correcta",
                }
                print(f"   {script}: Sintaxis OK")

            except SyntaxError as e:
                resultados_reportes[script] = {
                    "estado": "ERROR",
                    "error": f"Sintaxis invalida: {e}",
                }
                print(f"   {script}: Error de sintaxis - {e}")
            except Exception as e:
                resultados_reportes[script] = {"estado": "ERROR", "error": str(e)}
                print(f"   {script}: Error al verificar - {e}")
        else:
            resultados_reportes[script] = {
                "estado": "FALTA",
                "error": "Script no encontrado",
            }
            print(f"   {script}: Script faltante")

    # Verificar archivos de reporte existentes
    archivos_reporte = [
        "REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx",
        "reporte_inventario_completo_20260211_102953.xlsx",
    ]

    for archivo in archivos_reporte:
        if os.path.exists(archivo):
            stat = os.stat(archivo)
            tamano = stat.st_size
            resultados_reportes[f"reporte_{archivo}"] = {
                "estado": "OK",
                "tamano": tamano,
            }
            print(f"   Reporte existente: {archivo} ({tamano:,} bytes)")
        else:
            resultados_reportes[f"reporte_{archivo}"] = {
                "estado": "INFO",
                "mensaje": "Reporte no generado aun",
            }
            print(f"   Reporte no encontrado: {archivo}")

    return resultados_reportes


def validar_integridad_datos():
    """Validar integridad de datos en la base de datos"""

    print("\nVALIDANDO INTEGRIDAD DE DATOS")
    print("-" * 40)

    resultados_integridad = {}

    try:
        conn = sqlite3.connect("almacen_pinfra.db")
        cursor = conn.cursor()

        # Verificar consistencia de stocks
        cursor.execute(
            """
            SELECT
                SUM(stock_actual) as total_stock_productos,
                (SELECT SUM(cantidad) FROM entregas) as total_entregas,
                (SELECT SUM(cantidad_solicitada) FROM requisiciones_detalle) as total_solicitado
            FROM productos
        """
        )

        total_stock, total_entregas, total_solicitado = cursor.fetchone()

        resultados_integridad["consistencia_stock"] = {
            "total_stock": total_stock or 0,
            "total_entregas": total_entregas or 0,
            "total_solicitado": total_solicitado or 0,
        }

        print(f"   Stock total productos: {total_stock:,.0f}")
        print(f"   Total entregas: {total_entregas:,.0f}")
        print(f"   Total solicitado: {total_solicitado:,.0f}")

        # Verificar productos sin stock negativo
        cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual < 0")
        productos_negativos = cursor.fetchone()[0]

        if productos_negativos == 0:
            resultados_integridad["productos_negativos"] = {
                "estado": "✅ OK",
                "cantidad": 0,
            }
            print("   Productos con stock negativo: 0")
        else:
            resultados_integridad["productos_negativos"] = {
                "estado": "⚠️ ALERTA",
                "cantidad": productos_negativos,
            }
            print(f"   Productos con stock negativo: {productos_negativos}")

        # Verificar integridad referencial básica
        cursor.execute(
            """
            SELECT COUNT(*) FROM movimientos_inventario mi
            LEFT JOIN productos p ON mi.producto_id = p.id
            WHERE p.id IS NULL
        """
        )
        movimientos_huerfanos = cursor.fetchone()[0]

        if movimientos_huerfanos == 0:
            resultados_integridad["movimientos_huerfanos"] = {
                "estado": "✅ OK",
                "cantidad": 0,
            }
            print("   Movimientos huerfanos: 0")
        else:
            resultados_integridad["movimientos_huerfanos"] = {
                "estado": "⚠️ ALERTA",
                "cantidad": movimientos_huerfanos,
            }
            print(f"   Movimientos huerfanos: {movimientos_huerfanos}")

        conn.close()

    except Exception as e:
        resultados_integridad["error_general"] = {"estado": "❌ ERROR", "error": str(e)}
        print(f"   Error en validacion de integridad: {e}")

    return resultados_integridad


def mostrar_resultados_validacion(resultados):
    """Mostrar resumen de resultados de validación"""

    print("\n" + "=" * 70)
    print("RESUMEN DE VALIDACION DEL SISTEMA")
    print("=" * 70)

    # Contar resultados por categoría
    resumen_general = {
        "total_verificaciones": 0,
        "exitosas": 0,
        "errores": 0,
        "advertencias": 0,
    }

    for categoria, datos in resultados.items():
        print(f"\n{categoria.upper().replace('_', ' ')}:")
        exitos = 0
        errores = 0
        advertencias = 0

        if isinstance(datos, dict):
            for item, info in datos.items():
                if isinstance(info, dict) and "estado" in info:
                    estado = info["estado"]
                    if "✅" in estado:
                        exitos += 1
                    elif "❌" in estado:
                        errores += 1
                    elif "⚠️" in estado:
                        advertencias += 1

        resumen_general["total_verificaciones"] += exitos + errores + advertencias
        resumen_general["exitosas"] += exitos
        resumen_general["errores"] += errores
        resumen_general["advertencias"] += advertencias

        print(f"   Exitosas: {exitos}")
        print(f"   Errores: {errores}")
        print(f"   Advertencias: {advertencias}")

    print(f"\nRESUMEN GENERAL:")
    print(f"   Total verificaciones: {resumen_general['total_verificaciones']}")
    print(f"   Exitosas: {resumen_general['exitosas']}")
    print(f"   Errores: {resumen_general['errores']}")
    print(f"   Advertencias: {resumen_general['advertencias']}")

    if resumen_general["errores"] == 0:
        print("\nSISTEMA COMPLETAMENTE FUNCIONAL!")
        print("   Todas las validaciones pasaron exitosamente.")
    else:
        print(
            f"\nSe encontraron {resumen_general['errores']} errores que requieren atencion."
        )


def generar_reporte_validacion(resultados):
    """Generar reporte detallado de validación"""

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_reporte = f"reporte_validacion_sistema_{timestamp}.txt"

    with open(nombre_reporte, "w", encoding="utf-8") as f:
        f.write("REPORTE DE VALIDACIÓN INTEGRAL DEL SISTEMA\n")
        f.write("=" * 60 + "\n\n")
        f.write(
            f"Fecha de validación: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n"
        )

        for categoria, datos in resultados.items():
            f.write(f"{categoria.upper().replace('_', ' ')}\n")
            f.write("-" * 50 + "\n")

            if isinstance(datos, dict):
                for item, info in datos.items():
                    if isinstance(info, dict):
                        f.write(f"• {item}:\n")
                        for clave, valor in info.items():
                            f.write(f"  - {clave}: {valor}\n")
                        f.write("\n")
                    else:
                        f.write(f"• {item}: {info}\n\n")
            else:
                f.write(f"{datos}\n\n")

            f.write("\n")

    print(f"\nReporte detallado generado: {nombre_reporte}")


if __name__ == "__main__":
    try:
        resultados = validar_sistema_completo()
        print("\nValidacion del sistema completada.")
    except Exception as e:
        print(f"\nError durante la validacion: {e}")
        traceback.print_exc()
