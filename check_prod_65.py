import sqlite3

conn = sqlite3.connect(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
cursor = conn.cursor()

# Contar lotes
cursor.execute("SELECT COUNT(*) FROM trazabilidad_lotes_fifo WHERE producto_id = 65")
total = cursor.fetchone()[0]
print(f"Total lotes para producto 65: {total}")

if total > 0:
    cursor.execute(
        "SELECT id, cantidad_inicial, cantidad_disponible FROM trazabilidad_lotes_fifo WHERE producto_id = 65 LIMIT 5"
    )
    for row in cursor.fetchall():
        print(f"  Lote {row[0]}: Inicial={row[1]}, Disponible={row[2]}")

# Verificar stock del producto
cursor.execute("SELECT stock_actual FROM productos WHERE id = 65")
stock = cursor.fetchone()
if stock:
    print(f"Stock actual del producto 65: {stock[0]}")

conn.close()
