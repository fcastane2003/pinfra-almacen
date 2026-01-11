#!/usr/bin/env python
import sqlite3
from werkzeug.security import generate_password_hash

# Generar nuevo hash
new_pwd = "Admin@2026"
new_hash = generate_password_hash(new_pwd, method="pbkdf2:sha256")

print("🔑 NUEVA CONTRASEÑA GENERADA:")
print(f"   Contraseña: {new_pwd}")
print(f"   Hash: {new_hash}")

# Actualizar en BD
db = sqlite3.connect("instance/almacen_pinfra.db")
cursor = db.cursor()

cursor.execute(
    'UPDATE usuarios SET password_hash = ? WHERE username = "admin"', (new_hash,)
)
db.commit()

# Verificar
cursor.execute('SELECT password_hash FROM usuarios WHERE username = "admin"')
result = cursor.fetchone()
print(f"\n✅ Hash actualizado en BD:")
print(f"   {result[0][:50]}...")

# Probar verificar
from werkzeug.security import check_password_hash

is_valid = check_password_hash(result[0], new_pwd)
print(f"\n🔐 VERIFICACIÓN:")
print(f"   ¿Contraseña válida?: {is_valid}")

db.close()
