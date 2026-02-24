import sqlite3

databases = ["almacen.db", "almacen_pinfra.db", "pinfra.db"]

for dbname in databases:
    try:
        conn = sqlite3.connect(dbname)
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM requisiciones")
        count = c.fetchone()[0]
        print(f"✓ {dbname}: {count} requisiciones")

        # Mostrar un ejemplo
        c.execute("SELECT numero, fecha_solicitud FROM requisiciones LIMIT 1")
        ejemplo = c.fetchone()
        if ejemplo:
            print(f"  Ejemplo: {ejemplo[0]} | {ejemplo[1]}")

        conn.close()
    except Exception as e:
        print(f"✗ {dbname}: {str(e)[:50]}")
