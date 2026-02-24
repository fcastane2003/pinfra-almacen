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
    print("FOUND_ADMIN:" + str(user))
except Exception as e:
    print("ERROR_DB:", e)
    sys.exit(3)

# Try bcrypt first
try:
    import bcrypt

    try:
        ok = bcrypt.checkpw(b"admin123", pw.encode("utf-8"))
        print("MATCH" if ok else "NO_MATCH")
        sys.exit(0 if ok else 1)
    except Exception as e:
        print("ERROR_BCRYPT:", e)
        # fall through to werkzeug
except Exception as e:
    print("BCRYPT_NOT_AVAILABLE:", e)

# Fallback to werkzeug
try:
    from werkzeug.security import check_password_hash

    try:
        ok = check_password_hash(pw, "admin123")
        print("MATCH" if ok else "NO_MATCH")
        sys.exit(0 if ok else 1)
    except Exception as e:
        print("ERROR_WERKZEUG_CHECK:", e)
        sys.exit(4)
except Exception as e:
    print("WERKZEUG_NOT_AVAILABLE:", e)
    sys.exit(5)
