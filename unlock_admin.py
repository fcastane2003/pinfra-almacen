import sqlite3

db = sqlite3.connect("instance/almacen_pinfra.db")
cursor = db.cursor()

# Ver estado actual
cursor.execute(
    'SELECT id, username, intentos_fallidos, bloqueado_hasta FROM usuarios WHERE username = "admin"'
)
admin = cursor.fetchone()

if admin:
    print("📊 ESTADO ACTUAL DEL ADMIN:")
    print(f"   ID: {admin[0]}")
    print(f"   Username: {admin[1]}")
    print(f"   Intentos fallidos: {admin[2]}")
    print(f"   Bloqueado hasta: {admin[3]}")

    # Resetear
    cursor.execute(
        'UPDATE usuarios SET intentos_fallidos = 0, bloqueado_hasta = NULL WHERE username = "admin"'
    )
    db.commit()

    print(f"\n✅ USUARIO DESBLOQUEADO")
    print(f"   Intentos fallidos reset a: 0")
    print(f"   Bloqueado hasta: NULL")
else:
    print("❌ Usuario admin no encontrado")

db.close()
