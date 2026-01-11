#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Actualizar contraseña del admin en la BD restaurada"""

import sqlite3
from werkzeug.security import generate_password_hash

db_path = "instance/almacen_pinfra.db"
admin_password = "Pak!Pf4_@_T1#Oz"

# Hash con 12 rounds (igual que antes)
password_hash = generate_password_hash(
    admin_password, method="pbkdf2:sha256", salt_length=16
)

print("\n" + "=" * 80)
print("ACTUALIZAR CONTRASEÑA DEL ADMIN")
print("=" * 80 + "\n")

# Conectar
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar usuario actual
cursor.execute("SELECT id, username, nombre FROM usuarios WHERE username = 'admin'")
admin = cursor.fetchone()

if admin:
    print(f"👤 Usuario encontrado:")
    print(f"   ID: {admin[0]}")
    print(f"   Username: {admin[1]}")
    print(f"   Nombre: {admin[2]}\n")

    # Actualizar contraseña
    print(f"🔐 Actualizando contraseña...")
    cursor.execute(
        """
        UPDATE usuarios 
        SET password_hash = ?, 
            debe_cambiar_password = 0,
            bloqueado_hasta = NULL,
            intentos_fallidos = 0
        WHERE username = 'admin'
    """,
        (password_hash,),
    )

    conn.commit()

    # Verificar
    cursor.execute("SELECT password_hash FROM usuarios WHERE username = 'admin'")
    nueva_hash = cursor.fetchone()[0]

    if nueva_hash == password_hash:
        print(f"   ✅ Contraseña actualizada correctamente\n")
        print("=" * 80)
        print("✅ CONTRASEÑA DEL ADMIN ACTUALIZADA")
        print("=" * 80)
        print(f"\nCredenciales de acceso:")
        print(f"  Username: admin")
        print(f"  Password: {admin_password}")
        print(f"  URL: http://127.0.0.1:5000")
        print("\nℹ️  Puedes iniciar sesión con estas credenciales\n")
    else:
        print("   ❌ Error al actualizar\n")
else:
    print("❌ Usuario 'admin' no encontrado\n")

conn.close()
