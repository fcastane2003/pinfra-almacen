import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Verificar usuarios
cursor.execute("SELECT id, nombre, username FROM usuarios ORDER BY id")
usuarios = cursor.fetchall()
print("USUARIOS EN LA BASE DE DATOS:")
for u in usuarios:
    print(f"  ID={u[0]}, Nombre={u[1]}, Username={u[2]}")

# Verificar cantidad de productos
cursor.execute("SELECT COUNT(*) FROM productos")
productos_count = cursor.fetchone()[0]
print(f"\nTOTAL DE PRODUCTOS: {productos_count}")

# Mostrar productos si hay pocos
if productos_count <= 30:
    cursor.execute("SELECT id, sku, nombre FROM productos ORDER BY id")
    productos = cursor.fetchall()
    print("\nPRODUCTOS (primeros 10):")
    for p in productos[:10]:
        print(f"  ID={p[0]}, SKU={p[1]}, Nombre={p[2]}")
    if productos_count > 10:
        print(f"  ... y {productos_count - 10} más")

conn.close()
