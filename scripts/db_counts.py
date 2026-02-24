#!/usr/bin/env python3
"""
Encuentra la base de datos SQLite del proyecto y devuelve conteos para:
- usuarios
- requisiciones
- facturas
- ordenes de compra
- productos
- proveedores

El script intenta detectar tablas con nombres comunes y reporta los que encuentre.
"""
import sqlite3
import os
import glob

WORKDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Buscar archivos .db en locations comunes
candidates = []
for p in [
    WORKDIR,
    os.path.join(WORKDIR, "instance"),
    os.path.join(WORKDIR, "database"),
]:
    if os.path.isdir(p):
        candidates.extend(glob.glob(os.path.join(p, "*.db")))
        candidates.extend(glob.glob(os.path.join(p, "*.sqlite")))

if not candidates:
    # buscar recursivamente
    for root, dirs, files in os.walk(WORKDIR):
        for f in files:
            if f.endswith(".db") or f.endswith(".sqlite"):
                candidates.append(os.path.join(root, f))

if not candidates:
    print("No se encontró archivo de base de datos .db en el workspace.")
    raise SystemExit(1)

# Prefer archivos con 'almacen' o 'pinfra' en el nombre
candidates_sorted = sorted(
    candidates, key=lambda x: (0 if ("almacen" in x or "pinfra" in x) else 1, x)
)
DB_PATH = candidates_sorted[0]
print("Usando base de datos:", DB_PATH)

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# Obtener lista de tablas
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
rows = [r[0] for r in cur.fetchall()]
print("Tablas detectadas (parciales):", rows[:40])

# Mapas de nombres posibles
MAPS = {
    "usuarios": ["usuarios", "usuario", "users", "user"],
    "requisiciones": ["requisiciones", "requisicion", "requisitions"],
    "facturas": ["facturas", "factura", "invoices", "invoice"],
    "ordenes_compra": [
        "ordenes_compra",
        "orden_compra",
        "ordenes",
        "orden_compra_detalles",
    ],
    "productos": ["productos", "producto", "products", "product"],
    "proveedores": ["proveedores", "proveedor", "suppliers", "supplier"],
}

results = {}

for key, names in MAPS.items():
    found = None
    for n in names:
        if n in rows:
            found = n
            break
    if not found:
        # try case-insensitive match
        lower = {r.lower(): r for r in rows}
        for n in names:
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

conn.close()

print("\nResultados:")
for k, v in results.items():
    if v is None:
        print(f"- {k}: tabla no encontrada")
    elif "error" in v:
        print(f"- {k}: error consultando {v['table']}: {v['error']}")
    else:
        print(f"- {k}: {v['count']} (tabla: {v['table']})")
