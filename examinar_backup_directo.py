#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Examinar datos reales en el backup de la BD
"""
import sqlite3
import os

DB_PATH = r"backups\almacen_pinfra_COMPLETO_20260108_085029.db"

print("=" * 80)
print("REVISION DE BACKUP: ALMACEN PINFRA - DATOS REALES DE PRODUCCION")
print("=" * 80)
print(f"\nArchivo: {DB_PATH}")
print(f"Existe: {os.path.exists(DB_PATH)}\n")

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Obtener lista de todas las tablas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    print("TABLAS ENCONTRADAS:")
    print("-" * 80)
    for (table_name,) in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        print(f"  • {table_name:30} ({count} registros)")

    print("\n" + "=" * 80)
    print("RESUMEN DE DATOS PRINCIPALES")
    print("=" * 80)

    # PRODUCTOS
    print("\n📦 PRODUCTOS:")
    cursor.execute(
        """
        SELECT COUNT(*) as total,
               MIN(costo_unitario) as precio_min,
               MAX(costo_unitario) as precio_max,
               AVG(costo_unitario) as precio_promedio,
               SUM(stock_actual) as stock_total
        FROM productos
    """
    )
    row = cursor.fetchone()
    print(f"  Total: {row[0]}")
    print(f"  Precio min: ${row[1]:.2f}" if row[1] else "  Precio min: N/A")
    print(f"  Precio max: ${row[2]:.2f}" if row[2] else "  Precio max: N/A")
    print(f"  Precio promedio: ${row[3]:.2f}" if row[3] else "  Precio promedio: N/A")
    print(f"  Stock total: {row[4]} unidades" if row[4] else "  Stock total: N/A")

    # PRIMEROS 5 PRODUCTOS
    cursor.execute(
        """
        SELECT id, sku, nombre, costo_unitario, stock_actual
        FROM productos LIMIT 5
    """
    )
    print("\n  Primeros productos:")
    for row in cursor.fetchall():
        print(f"    - {row[1]} | {row[2]:40} | ${row[3]:8.2f} | Stock: {row[4]}")

    # USUARIOS
    print("\n👥 USUARIOS:")
    cursor.execute(
        """
        SELECT COUNT(*) as total
        FROM usuarios
    """
    )
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, username, email, activo FROM usuarios LIMIT 5
    """
    )
    print("  Primeros usuarios:")
    for row in cursor.fetchall():
        print(f"    - {row[1]:20} | {row[2]:30} | Activo: {row[3]}")

    # REQUISICIONES
    print("\n📋 REQUISICIONES:")
    cursor.execute(
        """
        SELECT COUNT(*) as total,
               COUNT(CASE WHEN estado = 'aprobada' THEN 1 END) as aprobadas,
               COUNT(CASE WHEN estado = 'pendiente' THEN 1 END) as pendientes,
               SUM(cantidad_total) as unidades_solicitadas
        FROM requisiciones
    """
    )
    row = cursor.fetchone()
    print(f"  Total: {row[0]}")
    print(f"  Aprobadas: {row[1]}")
    print(f"  Pendientes: {row[2]}")
    print(f"  Unidades solicitadas: {row[3]}")

    cursor.execute(
        """
        SELECT id, numero_requisicion, estado, cantidad_total, fecha_creacion
        FROM requisiciones LIMIT 5
    """
    )
    print("  Primeras requisiciones:")
    for row in cursor.fetchall():
        print(
            f"    - Req#{row[1]} | {row[2]:12} | Qty: {row[3]:6} | {str(row[4])[:10]}"
        )

    # ORDENES DE COMPRA
    print("\n🛒 ORDENES DE COMPRA:")
    cursor.execute(
        """
        SELECT COUNT(*) as total,
               COUNT(CASE WHEN estado = 'completada' THEN 1 END) as completadas,
               SUM(monto_total) as valor_total
        FROM orden_compra
    """
    )
    row = cursor.fetchone()
    print(f"  Total: {row[0]}")
    print(f"  Completadas: {row[1]}")
    print(f"  Valor total: ${row[2]:.2f}" if row[2] else "  Valor total: N/A")

    cursor.execute(
        """
        SELECT id, numero_orden, estado, monto_total, fecha_orden
        FROM orden_compra LIMIT 5
    """
    )
    print("  Primeras órdenes:")
    for row in cursor.fetchall():
        print(
            f"    - Ord#{row[1]} | {row[2]:12} | ${row[3]:10.2f} | {str(row[4])[:10]}"
        )

    # PROVEEDORES
    print("\n🏢 PROVEEDORES:")
    cursor.execute(
        """
        SELECT COUNT(*) as total
        FROM proveedores
    """
    )
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, nombre, ciudad, activo FROM proveedores LIMIT 5
    """
    )
    print("  Primeros proveedores:")
    for row in cursor.fetchall():
        print(f"    - {row[1]:30} | {row[2]:15} | Activo: {row[3]}")

    # UBICACIONES FIFO
    print("\n📍 UBICACIONES FIFO:")
    cursor.execute(
        """
        SELECT COUNT(*) as total
        FROM ubicaciones_fifo
    """
    )
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, codigo, fila, columna, nivel FROM ubicaciones_fifo LIMIT 5
    """
    )
    print("  Primeras ubicaciones:")
    for row in cursor.fetchall():
        print(f"    - {row[1]} | F:{row[2]} C:{row[3]} L:{row[4]}")

    # CATEGORIAS
    print("\n🏷️  CATEGORÍAS:")
    cursor.execute(
        """
        SELECT COUNT(*) as total
        FROM categorias_productos
    """
    )
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, nombre FROM categorias_productos
    """
    )
    print("  Categorías:")
    for row in cursor.fetchall():
        print(f"    - {row[1]}")

    # MARCAS
    print("\n🏭 MARCAS:")
    cursor.execute(
        """
        SELECT COUNT(*) as total
        FROM marcas
    """
    )
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, nombre FROM marcas
    """
    )
    print("  Marcas:")
    for row in cursor.fetchall():
        print(f"    - {row[1]}")

    # ROLES
    print("\n🔐 ROLES:")
    cursor.execute(
        """
        SELECT id, codigo, nombre FROM roles
    """
    )
    print("  Roles disponibles:")
    for row in cursor.fetchall():
        print(f"    - {row[2]:20} ({row[1]})")

    # ESTADO DE INTEGRIDAD
    print("\n" + "=" * 80)
    print("VALIDACION DE INTEGRIDAD")
    print("=" * 80)

    # Validar referencias
    cursor.execute(
        """
        SELECT COUNT(*) FROM productos WHERE categoria_id NOT IN (SELECT id FROM categorias_productos)
    """
    )
    bad_refs = cursor.fetchone()[0]
    print(f"\n✓ Productos sin categoría válida: {bad_refs}")

    cursor.execute(
        """
        SELECT COUNT(*) FROM usuarios WHERE rol_id NOT IN (SELECT id FROM roles) AND rol_id IS NOT NULL
    """
    )
    bad_refs = cursor.fetchone()[0]
    print(f"✓ Usuarios sin rol válido: {bad_refs}")

    print("\n" + "=" * 80)
    print("✅ REVISION COMPLETADA")
    print("=" * 80)

    conn.close()

except Exception as e:
    print(f"\n❌ Error al examinar backup: {e}")
    import traceback

    traceback.print_exc()
