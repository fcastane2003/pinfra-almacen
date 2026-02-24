import sqlite3, sys
from werkzeug.security import check_password_hash

DB = r"C:\Users\francisco.castaneda\almacen-pinfra\respaldos\respaldo 19 de febrero\almacen_pinfra.db"


def main():
    try:
        conn = sqlite3.connect(DB)
        cur = conn.cursor()
    except Exception as e:
        print("ERROR_CONN:", e)
        sys.exit(4)
    try:
        cur.execute("PRAGMA table_info('usuarios')")
        cols = cur.fetchall()
    except Exception as e:
        print("ERROR: no se pudo leer la tabla usuarios:", e)
        conn.close()
        sys.exit(4)
    colnames = [c[1] for c in cols]
    print("COLUMNS:" + ",".join(colnames))
    if "username" in colnames:
        qry = "SELECT id,username,password_hash FROM usuarios WHERE username='admin' LIMIT 1"
    elif "user" in colnames:
        qry = "SELECT id,user,password_hash FROM usuarios WHERE user='admin' LIMIT 1"
    else:
        pwcols = [
            c[1] for c in cols if "pass" in c[1].lower() or "hash" in c[1].lower()
        ]
        if not pwcols:
            print("ERROR: no password column")
            conn.close()
            sys.exit(5)
        pwcol = pwcols[0]
        usercol = (
            "username"
            if "username" in colnames
            else (colnames[0] if colnames else "id")
        )
        qry = f"SELECT {colnames[0]},{usercol},{pwcol} FROM usuarios LIMIT 1"
    try:
        cur.execute(qry)
        row = cur.fetchone()
    except Exception as e:
        print("ERROR: consulta falló:", e)
        conn.close()
        sys.exit(6)
    if not row:
        print("NO_ADMIN_FOUND")
        conn.close()
        sys.exit(2)
    uid = row[0]
    user = row[1]
    pw = row[2]
    print("FOUND_ADMIN:" + str(user))
    try:
        ok = check_password_hash(pw, "admin123")
    except Exception as e:
        print("ERROR_CHECK_HASH:" + str(e))
        conn.close()
        sys.exit(7)
    print("MATCH" if ok else "NO_MATCH")
    conn.close()


if __name__ == "__main__":
    main()
