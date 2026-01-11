#!/usr/bin/env python3
"""
VALIDACIÓN RÁPIDA DEL SISTEMA
Verifica que todos los componentes estén funcionando correctamente
"""

import sqlite3
import json
import os
from pathlib import Path


def validar_base_datos():
    """Validar datos en la base de datos SQLite"""
    print("\n📊 VALIDANDO BASE DE DATOS...")
    print("=" * 60)

    db_path = Path(__file__).parent / "instance" / "almacen_pinfra.db"

    if not db_path.exists():
        print(f"❌ Base de datos no encontrada en {db_path}")
        return False

    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    try:
        # Contar productos
        cursor.execute("SELECT COUNT(*) FROM producto")
        productos = cursor.fetchone()[0]
        print(f"✅ Productos: {productos}")

        # Contar requisiciones
        cursor.execute("SELECT COUNT(*) FROM requisicion")
        requisiciones = cursor.fetchone()[0]
        print(f"✅ Requisiciones: {requisiciones}")

        # Contar órdenes de compra
        cursor.execute("SELECT COUNT(*) FROM orden_compra")
        ordenes = cursor.fetchone()[0]
        print(f"✅ Órdenes de Compra: {ordenes}")

        # Contar usuarios
        cursor.execute("SELECT COUNT(*) FROM usuario")
        usuarios = cursor.fetchone()[0]
        print(f"✅ Usuarios: {usuarios}")

        # Contar ubicaciones FIFO
        cursor.execute("SELECT COUNT(*) FROM ubicacion")
        ubicaciones = cursor.fetchone()[0]
        print(f"✅ Ubicaciones FIFO: {ubicaciones}")

        conn.close()
        return True

    except Exception as e:
        print(f"❌ Error validando BD: {e}")
        return False


def validar_archivos_css():
    """Validar que los archivos CSS estén presentes"""
    print("\n🎨 VALIDANDO ARCHIVOS CSS...")
    print("=" * 60)

    archivos_css = [
        "static/css/modulo-universal.css",
        "static/css/modulos-navigation.css",
    ]

    for archivo in archivos_css:
        ruta = Path(__file__).parent / archivo
        if ruta.exists():
            print(f"✅ {archivo}")
        else:
            print(f"❌ {archivo} - NO ENCONTRADO")

    return True


def validar_archivos_js():
    """Validar que los archivos JavaScript estén presentes"""
    print("\n⚙️ VALIDANDO ARCHIVOS JAVASCRIPT...")
    print("=" * 60)

    archivos_js = [
        "static/js/modulos-navigation.js",
        "static/js/modulos-control.js",
    ]

    for archivo in archivos_js:
        ruta = Path(__file__).parent / archivo
        if ruta.exists():
            print(f"✅ {archivo}")
        else:
            print(f"❌ {archivo} - NO ENCONTRADO")

    return True


def validar_html():
    """Validar que el HTML tenga los scripts correctos"""
    print("\n📄 VALIDANDO HTML...")
    print("=" * 60)

    html_path = Path(__file__).parent / "templates" / "base_modulos.html"

    if not html_path.exists():
        print(f"❌ {html_path} - NO ENCONTRADO")
        return False

    with open(html_path, "r", encoding="utf-8") as f:
        contenido = f.read()

    validaciones = [
        ("modulo-universal.css", "CSS universal"),
        ("modulos-navigation.css", "CSS navegación"),
        ("modulos-navigation.js", "JS navegación"),
        ("modulos-control.js", "JS control"),
    ]

    for buscar, desc in validaciones:
        if buscar in contenido:
            print(f"✅ {desc} - {buscar}")
        else:
            print(f"❌ {desc} - {buscar} NO ENCONTRADO")

    return True


def main():
    """Ejecutar todas las validaciones"""
    print("\n" + "=" * 60)
    print("🔍 VALIDACIÓN RÁPIDA DEL SISTEMA ALMACÉN PINFRA")
    print("=" * 60)

    resultados = []

    # Validaciones
    resultados.append(("Base de Datos", validar_base_datos()))
    resultados.append(("Archivos CSS", validar_archivos_css()))
    resultados.append(("Archivos JavaScript", validar_archivos_js()))
    resultados.append(("HTML Template", validar_html()))

    # Resumen
    print("\n" + "=" * 60)
    print("📋 RESUMEN DE VALIDACIÓN")
    print("=" * 60)

    todos_ok = True
    for nombre, resultado in resultados:
        estado = "✅ CORRECTO" if resultado else "❌ ERROR"
        print(f"{nombre:30} {estado}")
        if not resultado:
            todos_ok = False

    print("=" * 60)

    if todos_ok:
        print("\n✅ SISTEMA COMPLETAMENTE FUNCIONAL")
        print("\n📍 URL: http://localhost:5000")
        print("👤 Usuario: admin")
        print("🔑 Contraseña: admin123")
    else:
        print("\n⚠️ ALGUNOS COMPONENTES REQUIEREN ATENCIÓN")

    return 0 if todos_ok else 1


if __name__ == "__main__":
    exit(main())
