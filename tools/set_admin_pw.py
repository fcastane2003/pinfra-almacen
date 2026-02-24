import bcrypt, sqlite3, os

PASSWORD = "admin123"
DB_PATHS = [
    "almacen_pinfra.db",
    os.path.join("respaldos", "respaldo 19 de febrero", "almacen_pinfra.db"),
]

h = bcrypt.hashpw(PASSWORD.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")

for db in DB_PATHS:
    if os.path.exists(db):
        print(f"Updating admin password in: {db}")
        conn = sqlite3.connect(db)
        cur = conn.cursor()
        cur.execute(
            "UPDATE usuarios SET password_hash = ?, intentos_fallidos = 0, bloqueado_hasta = NULL WHERE username = 'admin'",
            (h,),
        )
        conn.commit()
        print(f"Rows updated: {conn.total_changes}")
        conn.close()
    else:
        print(f"DB not found: {db}")

print("Done.")
