import sqlite3

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

# Contar cuántos productos tienen exactamente 40 unidades
cursor.execute(
    """SELECT COUNT(*) FROM (
    SELECT producto_id, SUM(cantidad_inicial) as total 
    FROM trazabilidad_lotes_fifo 
    GROUP BY producto_id
    HAVING total = 40
)"""
)
count_40 = cursor.fetchone()[0]
print(f"Productos con exactamente 40 unidades: {count_40}")

# Listar cuáles son
cursor.execute(
    """SELECT p.id, p.nombre, COUNT(l.id) as num_lotes, SUM(l.cantidad_inicial) as total
FROM trazabilidad_lotes_fifo l
JOIN producto p ON l.producto_id = p.id
GROUP BY l.producto_id
HAVING SUM(l.cantidad_inicial) = 40
ORDER BY p.nombre"""
)

print("\n=== PRODUCTOS CON 40 UNIDADES ===")
for row in cursor.fetchall():
    print(f"Producto {row[0]}: {row[1]} - {row[2]} lotes, {row[3]} unidades")

# Listar algunos productos con otros stocks
print("\n=== MUESTRA DE OTROS PRODUCTOS ===")
cursor.execute(
    """SELECT p.id, p.nombre, COUNT(l.id) as num_lotes, SUM(l.cantidad_inicial) as total
FROM trazabilidad_lotes_fifo l
JOIN producto p ON l.producto_id = p.id
GROUP BY l.producto_id
ORDER BY SUM(l.cantidad_inicial) DESC
LIMIT 10"""
)

for row in cursor.fetchall():
    print(f"Producto {row[0]}: {row[1]} - {row[2]} lotes, {row[3]} unidades")

conn.close()
