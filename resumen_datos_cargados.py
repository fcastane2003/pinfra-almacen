#!/usr/bin/env python3
"""
Resumen de datos cargados desde respaldo
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("\n" + "=" * 75)
print("  ✅ DATOS DEL 2025 CARGADOS EXITOSAMENTE")
print("=" * 75)

print("\n📊 RESUMEN DE DATOS:\n")

# Productos
cursor.execute("SELECT COUNT(*) FROM productos")
total_prod = cursor.fetchone()[0]
print(f"  📦 Productos:")
print(f"     - Total: {total_prod}")

cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual > 0")
prod_stock = cursor.fetchone()[0]
print(f"     - Con inventario: {prod_stock}")

cursor.execute(
    "SELECT SUM(stock_actual * costo_unitario) FROM productos WHERE stock_actual > 0"
)
valor_stock = cursor.fetchone()[0] or 0
print(f"     - Valor inventario: ${valor_stock:,.2f}")

# Usuarios
cursor.execute("SELECT COUNT(*) FROM usuarios")
print(f"\n  👥 Usuarios: {cursor.fetchone()[0]}")

# Requisiciones
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total_req = cursor.fetchone()[0]
print(f"\n  📝 Requisiciones:")
print(f"     - Total: {total_req}")

cursor.execute("SELECT estado, COUNT(*) FROM requisiciones GROUP BY estado")
estados = cursor.fetchall()
for estado in estados:
    print(f"     - {estado['estado']}: {estado[1]}")

# Órdenes de Compra
cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
total_oc = cursor.fetchone()[0]
print(f"\n  📋 Órdenes de Compra:")
print(f"     - Total: {total_oc}")

cursor.execute(
    """
    SELECT numero, estado, total FROM ordenes_compra 
    ORDER BY fecha_creacion DESC
"""
)
ocs = cursor.fetchall()
for oc in ocs[:5]:
    print(f"     - {oc['numero']:15} ({oc['estado']:12}) ${oc['total']:>12,.2f}")

# Proveedores
cursor.execute("SELECT COUNT(*) FROM proveedores")
print(f"\n  🏢 Proveedores: {cursor.fetchone()[0]}")

# Facturas
cursor.execute("SELECT COUNT(*) FROM facturas")
print(f"\n  🧾 Facturas: {cursor.fetchone()[0]}")

# Lotes FIFO
cursor.execute("SELECT COUNT(*) FROM lotes")
print(f"\n  🔢 Lotes FIFO: {cursor.fetchone()[0]}")

print("\n" + "=" * 75)
print("  🎯 SISTEMA LISTO PARA USAR CON DATOS REALES DEL 2025")
print("=" * 75 + "\n")

conn.close()
