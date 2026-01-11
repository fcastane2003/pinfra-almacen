import sqlite3

# Conectar a la BD anterior (backup)
backup_conn = sqlite3.connect("datos_iniciales/instance/almacen_pinfra.db")
backup_cursor = backup_conn.cursor()

# Conectar a la BD actual
current_conn = sqlite3.connect("instance/almacen_pinfra.db")
current_cursor = current_conn.cursor()

print("\n========== BACKUP DATABASE ==========")
backup_cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
backup_tables = {}
for table in backup_cursor.fetchall():
    table_name = table[0]
    backup_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = backup_cursor.fetchone()[0]
    backup_tables[table_name] = count
    if count > 0:
        print(f"  {table_name}: {count} registros")

print("\n========== CURRENT DATABASE ==========")
current_cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
current_tables = {}
for table in current_cursor.fetchall():
    table_name = table[0]
    current_cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    count = current_cursor.fetchone()[0]
    current_tables[table_name] = count
    if count > 0:
        print(f"  {table_name}: {count} registros")

print("\n========== COMPARATIVA ==========")
for table_name in sorted(set(list(backup_tables.keys()) + list(current_tables.keys()))):
    backup_count = backup_tables.get(table_name, 0)
    current_count = current_tables.get(table_name, 0)
    if backup_count != current_count:
        print(f"  {table_name}: backup={backup_count}, current={current_count}")

backup_conn.close()
current_conn.close()
