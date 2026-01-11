import sqlite3

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

# Ver todas las tablas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tablas disponibles:")
for table in tables:
    print(f"  - {table[0]}")

# Buscar la tabla de productos
if any("producto" in t[0].lower() for t in tables):
    producto_table = next(t[0] for t in tables if "producto" in t[0].lower())
    print(f"\nTrabajando con tabla: {producto_table}")

    # Intentar la query de nuevo
    cursor.execute(
        f"""SELECT id, nombre, 
                      (SELECT COUNT(*) FROM trazabilidad_lotes_fifo WHERE producto_id = {producto_table}.id) as lotes,
                      (SELECT SUM(cantidad_inicial) FROM trazabilidad_lotes_fifo WHERE producto_id = {producto_table}.id) as total
                      FROM {producto_table}
                      WHERE id IN (SELECT producto_id FROM trazabilidad_lotes_fifo)
                      ORDER BY total DESC
                      LIMIT 10"""
    )

    print("\n=== TOP 10 PRODUCTOS CON LOTES ===")
    for row in cursor.fetchall():
        print(f"Producto {row[0]}: {row[1]} - {row[2]} lotes, {row[3]} unidades")

conn.close()
