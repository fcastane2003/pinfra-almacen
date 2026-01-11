#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Examinar datos reales en el backup de la BD - CORREGIDO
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
        print(f"  • {table_name:30} ({count:3} registros)")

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
    print(f"  Precio mínimo: ${row[1]:.2f}" if row[1] else "  Precio mínimo: N/A")
    print(f"  Precio máximo: ${row[2]:.2f}" if row[2] else "  Precio máximo: N/A")
    print(f"  Precio promedio: ${row[3]:.2f}" if row[3] else "  Precio promedio: N/A")
    print(f"  Stock total: {row[4]} unidades" if row[4] else "  Stock total: N/A")

    # PRIMEROS 5 PRODUCTOS
    cursor.execute(
        """
        SELECT id, sku, nombre, costo_unitario, stock_actual
        FROM productos LIMIT 5
    """
    )
    print("\n  Primeros 5 productos:")
    for row in cursor.fetchall():
        print(f"    - {row[1]} | {row[2]:42} | ${row[3]:8.2f} | Stock: {row[4]}")

    # USUARIOS
    print("\n👥 USUARIOS:")
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, username, email, activo FROM usuarios LIMIT 5
    """
    )
    print("  Primeros 5 usuarios:")
    for row in cursor.fetchall():
        print(f"    - {row[1]:25} | {row[2]:35} | Activo: {'Sí' if row[3] else 'No'}")

    # REQUISICIONES
    print("\n📋 REQUISICIONES:")
    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    total_req = cursor.fetchone()[0]
    print(f"  Total: {total_req}")

    cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'aprobada'")
    aprobadas = cursor.fetchone()[0]
    print(f"  Aprobadas: {aprobadas}")

    cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'pendiente'")
    pendientes = cursor.fetchone()[0]
    print(f"  Pendientes: {pendientes}")

    cursor.execute("SELECT SUM(cantidad_solicitada) FROM requisiciones_detalle")
    total_unidades = cursor.fetchone()[0]
    print(f"  Unidades solicitadas (total): {total_unidades}")

    cursor.execute(
        """
        SELECT id, numero, estado, fecha_solicitud
        FROM requisiciones LIMIT 3
    """
    )
    print("  Primeras 3 requisiciones:")
    for row in cursor.fetchall():
        print(f"    - Req#{row[1]:8} | {row[2]:12} | {str(row[3])[:10]}")

    # ORDENES DE COMPRA
    print("\n🛒 ORDENES DE COMPRA:")
    cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
    total_oc = cursor.fetchone()[0]
    print(f"  Total: {total_oc}")

    cursor.execute("SELECT COUNT(*) FROM ordenes_compra WHERE estado = 'completada'")
    completadas = cursor.fetchone()[0]
    print(f"  Completadas: {completadas}")

    cursor.execute("SELECT SUM(total) FROM ordenes_compra")
    valor_total = cursor.fetchone()[0]
    print(
        f"  Valor total: ${valor_total:,.2f}" if valor_total else "  Valor total: N/A"
    )

    cursor.execute(
        """
        SELECT id, numero, estado, total, fecha_creacion
        FROM ordenes_compra LIMIT 3
    """
    )
    print("  Primeras 3 órdenes de compra:")
    for row in cursor.fetchall():
        print(
            f"    - Ord#{row[1]:8} | {row[2]:12} | ${row[3]:10.2f} | {str(row[4])[:10]}"
        )

    # PROVEEDORES
    print("\n🏢 PROVEEDORES:")
    cursor.execute("SELECT COUNT(*) FROM proveedores")
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute(
        """
        SELECT id, nombre FROM proveedores LIMIT 5
    """
    )
    print("  Proveedores:")
    for row in cursor.fetchall():
        print(f"    - {row[1]}")

    # FACTURAS
    print("\n📄 FACTURAS:")
    cursor.execute("SELECT COUNT(*) FROM facturas")
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute("SELECT SUM(monto_total) FROM facturas")
    valor = cursor.fetchone()[0]
    print(
        f"  Valor total facturado: ${valor:,.2f}"
        if valor
        else "  Valor total facturado: N/A"
    )

    # CATEGORIAS
    print("\n🏷️  CATEGORÍAS DE PRODUCTOS:")
    cursor.execute("SELECT COUNT(*) FROM categorias_productos")
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute("SELECT nombre FROM categorias_productos LIMIT 8")
    cats = [row[0] for row in cursor.fetchall()]
    for cat in cats:
        print(f"    - {cat}")

    # MARCAS
    print("\n🏭 MARCAS:")
    cursor.execute("SELECT COUNT(*) FROM marcas")
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    cursor.execute("SELECT nombre FROM marcas LIMIT 8")
    marcas = [row[0] for row in cursor.fetchall()]
    for marca in marcas:
        print(f"    - {marca}")

    # ROLES
    print("\n🔐 ROLES:")
    cursor.execute("SELECT id, codigo, nombre FROM roles")
    roles = cursor.fetchall()
    print(f"  Total: {len(roles)}")
    for role in roles[:6]:
        print(f"    - {role[2]:20} ({role[1]})")

    # MOVIMIENTOS DE INVENTARIO
    print("\n📊 MOVIMIENTOS DE INVENTARIO:")
    cursor.execute("SELECT COUNT(*) FROM movimientos_inventario")
    count = cursor.fetchone()[0]
    print(f"  Total registros: {count}")

    # ALERTAS
    print("\n⚠️  ALERTAS DEL SISTEMA:")
    cursor.execute("SELECT COUNT(*) FROM alertas")
    count = cursor.fetchone()[0]
    print(f"  Total: {count}")

    # AUDITORIA
    print("\n🔍 REGISTROS DE AUDITORIA:")
    cursor.execute("SELECT COUNT(*) FROM auditoria_logs")
    count = cursor.fetchone()[0]
    print(f"  Logs de auditoría: {count}")

    # ESTADO DE INTEGRIDAD
    print("\n" + "=" * 80)
    print("VALIDACION DE INTEGRIDAD")
    print("=" * 80)

    # Validar referencias
    cursor.execute(
        """
        SELECT COUNT(*) FROM productos 
        WHERE categoria_id NOT IN (SELECT id FROM categorias_productos)
    """
    )
    bad_refs = cursor.fetchone()[0]
    print(f"\n✓ Productos sin categoría válida: {bad_refs}")

    cursor.execute(
        """
        SELECT COUNT(*) FROM usuarios 
        WHERE rol_id NOT IN (SELECT id FROM roles) AND rol_id IS NOT NULL
    """
    )
    bad_refs = cursor.fetchone()[0]
    print(f"✓ Usuarios sin rol válido: {bad_refs}")

    cursor.execute(
        """
        SELECT COUNT(*) FROM requisiciones 
        WHERE solicitante_id NOT IN (SELECT id FROM usuarios)
    """
    )
    bad_refs = cursor.fetchone()[0]
    print(f"✓ Requisiciones con solicitante inválido: {bad_refs}")

    print("\n" + "=" * 80)
    print("✅ REVISION DE BACKUP COMPLETADA CON EXITO")
    print("=" * 80)

    conn.close()

except Exception as e:
    print(f"\n❌ Error al examinar backup: {e}")
    import traceback

    traceback.print_exc()
