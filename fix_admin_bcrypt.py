#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Corregir contraseña del admin usando bcrypt (método correcto)
"""

import bcrypt
import sqlite3

# Generar hash con bcrypt (el método que usa el modelo Usuario)
password = "admin123"
salt = bcrypt.gensalt(rounds=12)
hash_bcrypt = bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

print("🔑 CONFIGURANDO CONTRASEÑA PARA ADMIN CON BCRYPT")
print("=" * 60)
print(f"Contraseña: {password}")
print(f"Hash bcrypt: {hash_bcrypt}")

# Actualizar en BD
db = sqlite3.connect("instance/almacen_pinfra.db")
cursor = db.cursor()

cursor.execute(
    "UPDATE usuarios SET password_hash = ? WHERE username = 'admin'", (hash_bcrypt,)
)
db.commit()

print(f"\n✅ CONTRASEÑA ACTUALIZADA EN BD")

# Verificar
cursor.execute("SELECT password_hash FROM usuarios WHERE username = 'admin'")
result = cursor.fetchone()

if result:
    is_valid = bcrypt.checkpw(password.encode("utf-8"), result[0].encode("utf-8"))
    print(f"✅ VERIFICACIÓN: Contraseña válida = {is_valid}")
    print(f"   Hash almacenado: {result[0]}")
else:
    print("❌ Usuario admin no encontrado")

db.close()

print("\n" + "=" * 60)
print("📝 CREDENCIALES PARA ACCEDER:")
print("   Usuario: admin")
print("   Contraseña: admin123")
print("=" * 60)
