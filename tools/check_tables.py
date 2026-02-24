import sqlite3

p = "respaldos/almacen_pinfra_dryrun_20260224_122009.db"
for t in ["requisiciones", "ordenes_compra", "facturas"]:
    try:
        c = sqlite3.connect(p).cursor()
        cols = c.execute(f"PRAGMA table_info({t})").fetchall()
        print("TABLE", t)
        for col in cols:
            print(" ", col)
        print()
    except Exception as e:
        print("ERR", t, e)
