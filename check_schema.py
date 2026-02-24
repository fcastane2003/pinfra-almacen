import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()
c.execute("PRAGMA table_info(ordenes_compra_detalle)")
cols = c.fetchall()
print("CAMPOS EN ordenes_compra_detalle:")
for col in cols:
    print(f"  {col[1]}: {col[2]} - NULL={col[3]}, DEFAULT={col[4]}")
