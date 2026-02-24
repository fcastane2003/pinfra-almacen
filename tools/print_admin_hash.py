import sqlite3, sys

DB = r"C:\Users\francisco.castaneda\almacen-pinfra\respaldos\respaldo 19 de febrero\almacen_pinfra.db"
try:
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, username, password_hash FROM usuarios WHERE username='admin' LIMIT 1"
    )
    row = cur.fetchone()
    if not row:
        print("NO_ADMIN_FOUND")
        sys.exit(2)
    uid, user, pw = row
    # Print raw hash safely
    print("PASSWORD_HASH:", repr(pw))
    conn.close()
except Exception as e:
    print("ERROR:", e)
    sys.exit(1)
