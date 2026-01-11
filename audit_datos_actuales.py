#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Audit completo de datos actuales en la BD
"""

import sqlite3
import sys
import io
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB_PATH = "instance/almacen_pinfra.db"

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n" + "=" * 80)
    print("AUDIT DE DATOS ACTUALES EN LA BD")
    print("=" * 80 + "\n")

    # Usuarios
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    total_usuarios = cursor.fetchone()[0]
    print(f"👤 Usuarios: {total_usuarios}")
    cursor.execute(
        "SELECT id, username, nombre, rol_id FROM usuarios ORDER BY username"
    )
    usuarios = cursor.fetchall()
    for user in usuarios[:5]:
        print(f"   - {user[1]} ({user[2]}) [ID: {user[0]}]")
    if len(usuarios) > 5:
        print(f"   ... y {len(usuarios) - 5} más")

    # Productos
    cursor.execute("SELECT COUNT(*) FROM productos")
    total_productos = cursor.fetchone()[0]
    print(f"\n📦 Productos: {total_productos}")
    cursor.execute("SELECT sku, nombre FROM productos ORDER BY sku LIMIT 3")
    productos = cursor.fetchall()
    for prod in productos:
        print(f"   - {prod[0]}: {prod[1]}")
    if total_productos > 3:
        print(f"   ... y {total_productos - 3} más")

    # Requisiciones por año
    print(f"\n📋 Requisiciones:")
    cursor.execute(
        """
        SELECT 
            strftime('%Y', fecha_solicitud) as anio,
            COUNT(*) as total
        FROM requisiciones
        GROUP BY anio
        ORDER BY anio DESC
    """
    )
    reqs_por_anio = cursor.fetchall()
    for anio, count in reqs_por_anio:
        print(f"   - {anio}: {count}")

    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    total_reqs = cursor.fetchone()[0]
    print(f"   Total: {total_reqs}")

    # Facturas por año
    print(f"\n📄 Facturas:")
    cursor.execute(
        """
        SELECT 
            strftime('%Y', fecha_factura) as anio,
            COUNT(*) as total
        FROM facturas
        GROUP BY anio
        ORDER BY anio DESC
    """
    )
    fact_por_anio = cursor.fetchall()
    for anio, count in fact_por_anio:
        print(f"   - {anio}: {count}")

    cursor.execute("SELECT COUNT(*) FROM facturas")
    total_facturas = cursor.fetchone()[0]
    print(f"   Total: {total_facturas}")

    # Órdenes de compra
    cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
    total_ordenes = cursor.fetchone()[0]
    print(f"\n🛒 Órdenes de Compra: {total_ordenes}")

    # Proveedores
    cursor.execute("SELECT COUNT(*) FROM proveedores")
    total_proveedores = cursor.fetchone()[0]
    print(f"\n🏢 Proveedores: {total_proveedores}")

    # Roles
    cursor.execute("SELECT COUNT(*) FROM roles")
    total_roles = cursor.fetchone()[0]
    print(f"\n👔 Roles: {total_roles}")
    cursor.execute("SELECT id, codigo, nombre FROM roles")
    roles = cursor.fetchall()
    for rol in roles:
        print(f"   - {rol[1]} ({rol[2]}) [ID: {rol[0]}]")

    # Permisos por rol
    print(f"\n🔐 Permisos por Rol:")
    cursor.execute(
        "SELECT rol_id, COUNT(DISTINCT modulo) as modulos FROM roles_privilegios WHERE permitido = 1 GROUP BY rol_id"
    )
    permisos = cursor.fetchall()
    for rol_id, modulos_count in permisos:
        cursor.execute("SELECT nombre FROM roles WHERE id = ?", (rol_id,))
        rol_nombre = cursor.fetchone()
        if rol_nombre:
            print(f"   - {rol_nombre[0]}: {modulos_count} módulos")

    print("\n" + "=" * 80)
    print("RESUMEN ESPERADO VS ACTUAL")
    print("=" * 80)
    print(f"Usuarios:      {total_usuarios} (esperado: 15)")
    print(f"Productos:     {total_productos} (esperado: 104)")
    print(f"Requisiciones: {total_reqs} (esperado: ~77 de 2025 + del 2026)")
    print(f"Facturas:      {total_facturas} (esperado: ~9 de 2025 + 1 de 2026)")
    print(f"Proveedores:   {total_proveedores}")
    print(f"Órdenes:       {total_ordenes}")

    # Buscar respaldos
    print("\n" + "=" * 80)
    print("BÚSQUEDA DE RESPALDOS")
    print("=" * 80)

    import os
    import glob

    respaldos = (
        glob.glob("instance/almacen_pinfra_backup*")
        + glob.glob("instance/*backup*")
        + glob.glob("*backup*db*")
    )
    if respaldos:
        print(f"\n✓ Respaldos encontrados:")
        for resp in respaldos:
            size = os.path.getsize(resp) if os.path.exists(resp) else 0
            print(f"   - {resp} ({size / 1024:.2f} KB)")
    else:
        print("\n✗ No se encontraron respaldos en directorios comunes")

        # Buscar en todo el árbol de directorios
        print("\n📍 Buscando en subdirectorios...")
        for root, dirs, files in os.walk("."):
            # Evitar directorios profundos o especiales
            if root.count(os.sep) > 3 or "venv" in root or "__pycache__" in root:
                continue
            for file in files:
                if "backup" in file.lower() and (
                    "db" in file.lower() or "sql" in file.lower()
                ):
                    full_path = os.path.join(root, file)
                    size = os.path.getsize(full_path)
                    print(f"   - {full_path} ({size / 1024:.2f} KB)")

    conn.close()

except Exception as e:
    print(f"[ERROR] {str(e)}")
    import traceback

    traceback.print_exc()
