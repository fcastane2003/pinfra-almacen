import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("ANALISIS DE DATOS EN BASE DE DATOS")
print("=" * 80)

# OC por número
print("\nORDENES DE COMPRA EN LA BD:")
cursor.execute(
    """
    SELECT oc.id, oc.numero, oc.estado, SUM(ocd.cantidad) as total_cantidad
    FROM ordenes_compra oc
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
    GROUP BY oc.id
    ORDER BY oc.id
"""
)
ordenes = cursor.fetchall()
for oc_id, numero, estado, cantidad in ordenes:
    cantidad = int(cantidad) if cantidad else 0
    print(
        f"  ID={oc_id:<3} Numero={numero:<15} Estado={estado:<12} Cantidad={cantidad:<8}"
    )

print("\n" + "=" * 80)

# Totales
print("\nTOTALES:")
cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id = 1"
)
oc_ini = int(cursor.fetchone()[0] or 0)
print(f"  OC-INICIAL (ID=1): {oc_ini}")

cursor.execute(
    "SELECT SUM(cantidad) FROM ordenes_compra_detalle WHERE orden_compra_id != 1"
)
otras_oc = int(cursor.fetchone()[0] or 0)
print(f"  Otras OC (ID!=1): {otras_oc}")

cursor.execute("SELECT SUM(cantidad_entregada) FROM requisiciones_detalle")
req = int(cursor.fetchone()[0] or 0)
print(f"  Requisiciones: {req}")

cursor.execute("SELECT SUM(stock_actual) FROM productos WHERE activo = 1")
stock = int(cursor.fetchone()[0] or 0)
print(f"  Stock en BD: {stock}")

print(f"\n  Calculo: {oc_ini} + {otras_oc} - {req} = {oc_ini + otras_oc - req}")
print(f"  Stock real: {stock}")
print(f"  Diferencia: {abs((oc_ini + otras_oc - req) - stock)}")

conn.close()

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Ver tablas
print("\n" + "=" * 80)
print("TABLAS DISPONIBLES")
print("=" * 80)
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
tables = [t[0] for t in cursor.fetchall()]
for table in tables:
    print(f"  - {table}")

print(f"\nTotal: {len(tables)} tablas")

# Verificar si existen las tablas de órdenes
print("\n" + "=" * 80)
print("VERIFICACIÓN DE TABLAS DE ÓRDENES")
print("=" * 80)

for table_name in [
    "ordenes_compra",
    "ordenes_compra_detalle",
    "requisiciones",
    "requisiciones_detalle",
]:
    if table_name in tables:
        cursor.execute(f"SELECT COUNT(*) as cnt FROM {table_name}")
        count = cursor.fetchone()["cnt"]
        print(f"✓ {table_name}: {count} registros")
    else:
        print(f"✗ {table_name}: NO EXISTE")

conn.close()
