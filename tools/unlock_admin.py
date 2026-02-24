import sqlite3, os

DB_PATHS = [
    "almacen_pinfra.db",
    os.path.join("respaldos", "respaldo 19 de febrero", "almacen_pinfra.db"),
]
for db in DB_PATHS:
    if os.path.exists(db):
        conn = sqlite3.connect(db)
        cur = conn.cursor()
        cur.execute(
            "UPDATE usuarios SET intentos_fallidos = 0, bloqueado_hasta = NULL WHERE username='admin'"
        )
        conn.commit()
        print(f"{db}: rows updated={conn.total_changes}")
        conn.close()
    else:
        print(f"{db}: not found")
