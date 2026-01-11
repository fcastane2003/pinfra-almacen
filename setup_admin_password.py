#!/usr/bin/env python
import sqlite3
from werkzeug.security import generate_password_hash

# Contraseña simple y fácil de recordar
new_pwd = "admin123"
new_hash = generate_password_hash(new_pwd, method="pbkdf2:sha256")

print("🔑 CONFIGURANDO CONTRASEÑA PARA ADMIN")
print("=" * 60)

# Actualizar en BD
db = sqlite3.connect("instance/almacen_pinfra.db")
cursor = db.cursor()

cursor.execute(
    'UPDATE usuarios SET password_hash = ? WHERE username = "admin"', (new_hash,)
)
db.commit()

print(f"\n✅ CONTRASEÑA ACTUALIZADA")
print(f"   Username: admin")
print(f"   Contraseña: {new_pwd}")
print(f"\n🔒 Hash generado: {new_hash[:50]}...")

# Verificar
from werkzeug.security import check_password_hash

cursor.execute('SELECT password_hash FROM usuarios WHERE username = "admin"')
result = cursor.fetchone()
is_valid = check_password_hash(result[0], new_pwd)

print(f"\n✅ VERIFICACIÓN: Contraseña válida = {is_valid}")

db.close()

print("\n" + "=" * 60)
print("📝 CREDENCIALES PARA ACCEDER:")
print("   Usuario: admin")
print("   Contraseña: admin123")
print("=" * 60)
