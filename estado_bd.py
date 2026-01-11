import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=== ESTADO ACTUAL DE LA BASE DE DATOS ===\n")

cursor.execute("SELECT COUNT(*) FROM productos")
print(f"Productos: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM proveedores")
print(f"Proveedores: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
print(f"Órdenes de Compra: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM requisiciones")
print(f"Requisiciones: {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM lotes")
print(f"Lotes (FIFO): {cursor.fetchone()[0]}")

cursor.execute("SELECT COUNT(*) FROM usuarios")
print(f"Usuarios: {cursor.fetchone()[0]}")

# Verificar OC-INICIAL
cursor.execute("SELECT COUNT(*) FROM ordenes_compra WHERE numero LIKE '%INICIAL%'")
print(f"\nOC-INICIAL: {cursor.fetchone()[0]} registros")

conn.close()
