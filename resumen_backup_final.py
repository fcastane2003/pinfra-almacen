#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3
import os

DB_PATH = r"backups\almacen_pinfra_COMPLETO_20260108_085029.db"

print("=" * 80)
print("REVISION DE BACKUP: ALMACEN PINFRA - DATOS REALES DE PRODUCCION")
print("=" * 80)
print(f"\nArchivo: {DB_PATH}")
print(f"Existe: {os.path.exists(DB_PATH)}\n")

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
    SELECT COUNT(*), MIN(costo_unitario), MAX(costo_unitario),
           AVG(costo_unitario), SUM(stock_actual)
    FROM productos
"""
)
row = cursor.fetchone()
print(f"  Total: {row[0]}")
print(f"  Precio mínimo: ${row[1]:.2f}" if row[1] else "  Precio mínimo: N/A")
print(f"  Precio máximo: ${row[2]:.2f}" if row[2] else "  Precio máximo: N/A")
print(f"  Precio promedio: ${row[3]:.2f}" if row[3] else "  Precio promedio: N/A")
print(f"  Stock total: {row[4]} unidades")

cursor.execute(
    "SELECT sku, nombre, costo_unitario, stock_actual FROM productos LIMIT 3"
)
print("\n  Primeros 3 productos:")
for sku, nombre, precio, stock in cursor.fetchall():
    print(f"    - {sku} | {nombre:44} | ${precio:8.2f} | Stock: {stock}")

# USUARIOS
print("\n👥 USUARIOS:")
cursor.execute("SELECT COUNT(*) FROM usuarios")
print(f"  Total: {cursor.fetchone()[0]}")

cursor.execute("SELECT username, email FROM usuarios LIMIT 3")
print("  Primeros 3 usuarios:")
for username, email in cursor.fetchall():
    print(f"    - {username:25} | {email}")

# REQUISICIONES
print("\n📋 REQUISICIONES:")
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total_req = cursor.fetchone()[0]
print(f"  Total: {total_req}")

cursor.execute("SELECT SUM(cantidad_solicitada) FROM requisiciones_detalle")
total_unidades = cursor.fetchone()[0]
print(f"  Unidades solicitadas: {total_unidades}")

cursor.execute("SELECT numero, estado, fecha_solicitud FROM requisiciones LIMIT 3")
print("  Primeras 3 requisiciones:")
for numero, estado, fecha in cursor.fetchall():
    print(f"    - {numero} | {estado:12} | {str(fecha)[:10]}")

# ORDENES DE COMPRA
print("\n🛒 ORDENES DE COMPRA:")
cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
print(f"  Total: {cursor.fetchone()[0]}")

cursor.execute("SELECT SUM(total) FROM ordenes_compra")
valor_total = cursor.fetchone()[0]
print(f"  Valor total: ${valor_total:,.2f}" if valor_total else "  Valor total: N/A")

cursor.execute("SELECT numero, estado, total FROM ordenes_compra LIMIT 3")
print("  Primeras 3 órdenes:")
for numero, estado, total in cursor.fetchall():
    print(f"    - {numero} | {estado:12} | ${total:10.2f}")

# FACTURAS
print("\n📄 FACTURAS:")
cursor.execute("SELECT COUNT(*) FROM facturas")
print(f"  Total: {cursor.fetchone()[0]}")

cursor.execute("SELECT SUM(total) FROM facturas")
valor = cursor.fetchone()[0]
print(f"  Valor total: ${valor:,.2f}" if valor else "  Valor total: N/A")

# RESUMEN
print("\n🏷️  CATEGORÍAS: ", end="")
cursor.execute("SELECT COUNT(*) FROM categorias_productos")
print(f"{cursor.fetchone()[0]} total")

print("🏭 MARCAS: ", end="")
cursor.execute("SELECT COUNT(*) FROM marcas")
print(f"{cursor.fetchone()[0]} total")

print("🏢 PROVEEDORES: ", end="")
cursor.execute("SELECT COUNT(*) FROM proveedores")
print(f"{cursor.fetchone()[0]} total")

print("📊 MOVIMIENTOS: ", end="")
cursor.execute("SELECT COUNT(*) FROM movimientos_inventario")
print(f"{cursor.fetchone()[0]} registros")

print("⚠️  ALERTAS: ", end="")
cursor.execute("SELECT COUNT(*) FROM alertas")
print(f"{cursor.fetchone()[0]} alertas")

print("🔍 AUDITORIA: ", end="")
cursor.execute("SELECT COUNT(*) FROM auditoria_logs")
print(f"{cursor.fetchone()[0]} logs")

print("\n" + "=" * 80)
print("VALIDACION DE INTEGRIDAD")
print("=" * 80)

cursor.execute(
    """
    SELECT COUNT(*) FROM productos 
    WHERE categoria_id NOT IN (SELECT id FROM categorias_productos)
"""
)
print(f"✓ Productos sin categoría válida: {cursor.fetchone()[0]}")

cursor.execute(
    """
    SELECT COUNT(*) FROM usuarios 
    WHERE rol_id NOT IN (SELECT id FROM roles) AND rol_id IS NOT NULL
"""
)
print(f"✓ Usuarios sin rol válido: {cursor.fetchone()[0]}")

print("\n" + "=" * 80)
print("✅ REVISION DE BACKUP COMPLETADA")
print("=" * 80)

conn.close()
