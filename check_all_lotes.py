import sqlite3

conn = sqlite3.connect(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
cursor = conn.cursor()

# Ver cuántos lotes diferentes hay
cursor.execute(
    """SELECT producto_id, COUNT(*) as count, SUM(cantidad_inicial) as total 
                  FROM trazabilidad_lotes_fifo 
                  GROUP BY producto_id 
                  ORDER BY producto_id LIMIT 20"""
)

print("=== PRODUCTOS CON LOTES ===")
results = cursor.fetchall()
for row in results:
    print(f"Producto {row[0]}: {row[1]} lotes, Total unidades: {row[2]}")

if not results:
    print("No hay lotes en la BD")

conn.close()
