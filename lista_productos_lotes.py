import sqlite3

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

# Ver estructura de la tabla productos
cursor.execute("PRAGMA table_info(productos)")
columns = cursor.fetchall()
print("Columnas en tabla 'productos':")
for col in columns:
    print(f"  - {col[1]}: {col[2]}")

# Ahora hacer la query correctamente
cursor.execute(
    """SELECT p.id, p.nombre,
                  (SELECT COUNT(*) FROM trazabilidad_lotes_fifo WHERE producto_id = p.id) as lotes,
                  (SELECT SUM(cantidad_inicial) FROM trazabilidad_lotes_fifo WHERE producto_id = p.id) as total
                  FROM productos p
                  WHERE p.id IN (SELECT DISTINCT producto_id FROM trazabilidad_lotes_fifo)
                  ORDER BY total DESC
                  LIMIT 15"""
)

print("\n=== TOP 15 PRODUCTOS CON LOTES ===")
for row in cursor.fetchall():
    print(f"Producto {row[0]:3}: {row[1]:40} - {row[2]} lotes, {row[3]:5} unidades")

# Contar cuántos tiene 40
cursor.execute(
    """SELECT COUNT(*) FROM (
    SELECT COUNT(*) FROM trazabilidad_lotes_fifo WHERE producto_id = p.id) as total
    FROM productos p
    WHERE (SELECT SUM(cantidad_inicial) FROM trazabilidad_lotes_fifo WHERE producto_id = p.id) = 40
)"""
)

conn.close()
