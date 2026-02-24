import sqlite3

# Conectar a la base de datos
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Contar lotes
cursor.execute("SELECT COUNT(*) FROM lotes")
total_lotes = cursor.fetchone()[0]
print(f"Total de lotes: {total_lotes}")

# Lotes con cantidad_disponible > 0
cursor.execute("SELECT COUNT(*) FROM lotes WHERE cantidad_disponible > 0")
lotes_con_stock = cursor.fetchone()[0]
print(f"Lotes con cantidad_disponible > 0: {lotes_con_stock}")

# Primeros 3 lotes
cursor.execute(
    "SELECT id, producto_id, cantidad_disponible, codigo_lote FROM lotes LIMIT 3"
)
lotes = cursor.fetchall()
print("\nPrimeros 3 lotes:")
for lote in lotes:
    print(
        f"  ID: {lote[0]}, Producto ID: {lote[1]}, Cantidad: {lote[2]}, Código: {lote[3]}"
    )

# Total de productos
cursor.execute("SELECT COUNT(*) FROM productos")
total_productos = cursor.fetchone()[0]
print(f"\nTotal de productos: {total_productos}")

# Productos con stock > 0
cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual > 0")
productos_con_stock = cursor.fetchone()[0]
print(f"Productos con stock_actual > 0: {productos_con_stock}")

conn.close()
