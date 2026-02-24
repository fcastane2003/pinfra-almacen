import sqlite3

DB = "almacen_pinfra.db"


def main():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cols = cur.execute("PRAGMA table_info(productos)").fetchall()
    col_names = [c[1] for c in cols]
    print("Columnas productos:", col_names)

    if "costo_unitario" not in col_names:
        print("No existe costo_unitario: añadiendo columna con DEFAULT 0.0")
        cur.execute("ALTER TABLE productos ADD COLUMN costo_unitario REAL DEFAULT 0.0")
        conn.commit()
    else:
        print("Columna costo_unitario ya existe")

    # Count NULLs before
    nulls = cur.execute(
        "SELECT COUNT(*) FROM productos WHERE costo_unitario IS NULL"
    ).fetchone()[0]
    print("Productos con costo_unitario NULL antes update:", nulls)

    updated = cur.execute(
        "UPDATE productos SET costo_unitario = 0 WHERE costo_unitario IS NULL"
    ).rowcount
    conn.commit()
    print("Registros actualizados (rowcount):", updated)

    nulls_after = cur.execute(
        "SELECT COUNT(*) FROM productos WHERE costo_unitario IS NULL"
    ).fetchone()[0]
    total = cur.execute("SELECT COUNT(*) FROM productos").fetchone()[0]
    print("Productos con costo_unitario NULL después update:", nulls_after)
    print("Total productos:", total)

    # List a sample of affected rows (if any)
    sample = cur.execute(
        "SELECT id, sku, nombre FROM productos WHERE costo_unitario = 0 LIMIT 20"
    ).fetchall()
    print("Muestra de productos con costo_unitario = 0 (hasta 20):")
    for r in sample:
        print(r)

    conn.close()


if __name__ == "__main__":
    main()
