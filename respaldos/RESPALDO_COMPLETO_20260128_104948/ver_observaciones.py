import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Ver qué hay en las observaciones
cursor.execute(
    """
    SELECT observaciones, COUNT(*) as total
    FROM movimientos_inventario
    WHERE tipo = 'SALIDA'
    GROUP BY observaciones
    ORDER BY total DESC
"""
)

print("[*] Observaciones en movimientos SALIDA:")
for row in cursor.fetchall():
    print(f'  "{row[0]}": {row[1]} registros')

conn.close()
