import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Check FIFO tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
all_tables = cursor.fetchall()
print("=== ALL TABLES ===")
fifo_tables = [t[0] for t in all_tables if "trazabilidad" in t[0] or "fifo" in t[0]]
print(f"FIFO-related tables: {fifo_tables}")

# Check if trazabilidad_lotes_fifo exists
cursor.execute(
    "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='trazabilidad_lotes_fifo'"
)
if cursor.fetchone()[0] > 0:
    cursor.execute("SELECT COUNT(*) FROM trazabilidad_lotes_fifo")
    count = cursor.fetchone()[0]
    print(f"\n✓ trazabilidad_lotes_fifo exists with {count} records")

    if count > 0:
        cursor.execute(
            "SELECT id, producto_id, cantidad_inicial, estado FROM trazabilidad_lotes_fifo LIMIT 3"
        )
        print("Sample records:")
        for row in cursor.fetchall():
            print(f"  {row}")
else:
    print("\n✗ trazabilidad_lotes_fifo table NOT FOUND")

# List all available tables
print("\n=== ALL TABLES IN DATABASE ===")
for table in all_tables[:25]:
    print(f"  {table[0]}")

conn.close()
