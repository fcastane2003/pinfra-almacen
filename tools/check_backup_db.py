import sqlite3, os, sys
from pathlib import Path

if len(sys.argv) < 2:
    print("Usage: check_backup_db.py <path_to_db>")
    sys.exit(2)

DB = sys.argv[1]
print("Checking DB:", DB)
if not os.path.exists(DB):
    print("DB not found")
    sys.exit(1)

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
print("Tables found (sample):", tables[:50])

MAPS = {
    "usuarios": ["usuarios", "usuario", "users", "user"],
    "requisiciones": ["requisiciones", "requisicion", "requisitions"],
    "facturas": ["facturas", "factura", "invoices", "invoice"],
    "ordenes_compra": ["ordenes_compra", "orden_compra", "ordenes", "ordenes_compra"],
    "productos": ["productos", "producto", "products", "product"],
    "proveedores": ["proveedores", "proveedor", "suppliers", "supplier"],
}

results = {}
for key, names in MAPS.items():
    found = None
    lower = {r.lower(): r for r in tables}
    for n in names:
        if n in tables:
            found = n
            break
        if n.lower() in lower:
            found = lower[n.lower()]
            break
    if not found:
        results[key] = None
        continue
    try:
        cur.execute(f"SELECT COUNT(1) FROM {found}")
        c = cur.fetchone()[0]
        results[key] = {"table": found, "count": c}
    except Exception as e:
        results[key] = {"table": found, "error": str(e)}

# Check admin password
admin_ok = None
admin_hash = None
if "usuarios" in tables or "Usuarios" in tables:
    # find actual users table name
    utable = None
    for t in tables:
        if t.lower() == "usuarios" or t.lower() == "usuario" or t.lower() == "users":
            utable = t
            break
    if utable:
        try:
            cur.execute(
                f"SELECT username, password_hash FROM {utable} WHERE username = ? LIMIT 1",
                ("admin",),
            )
            row = cur.fetchone()
            if row:
                admin_hash = row[1]
                # try check with werkzeug
                try:
                    from werkzeug.security import check_password_hash

                    admin_ok = check_password_hash(admin_hash, "admin123")
                except Exception:
                    admin_ok = "cannot_verify_no_werkzeug"
        except Exception as e:
            pass

conn.close()

print("\nCounts:")
for k, v in results.items():
    if v is None:
        print(f"- {k}: tabla no encontrada")
    elif "error" in v:
        print(f"- {k}: error consultando {v['table']}: {v['error']}")
    else:
        print(f"- {k}: {v['count']} (tabla: {v['table']})")

print("\nAdmin password check:")
print(" admin_hash:", "present" if admin_hash else "no admin row")
print(" admin_ok:", admin_ok)
