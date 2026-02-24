import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

c.execute(
    "SELECT id, username, email FROM usuarios WHERE username='admin' OR email='admin@pinfra.com.mx';"
)
rows = c.fetchall()
for row in rows:
    print(row)

conn.close()
from werkzeug.security import generate_password_hash
from datetime import datetime

DB_PATH = "instance/almacen_pinfra.db"
ADMIN_USERNAME = "admin"
ADMIN_EMAIL = "admin@pinfra.com.mx"
NEW_PASSWORD = "admin123"

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Actualizar contraseña, activo y actualizado_en
password_hash = generate_password_hash(NEW_PASSWORD)
now = datetime.utcnow().isoformat(sep=" ")

c.execute(
    """
UPDATE usuarios
SET password_hash=?, activo=1, actualizado_en=?
WHERE username=? OR email=?
""",
    (password_hash, now, ADMIN_USERNAME, ADMIN_EMAIL),
)
conn.commit()

c.execute(
    "SELECT id, username, email, activo FROM usuarios WHERE username=? OR email=?",
    (ADMIN_USERNAME, ADMIN_EMAIL),
)
rows = c.fetchall()
for row in rows:
    print("Usuario actualizado:", row)

conn.close()
print("Contraseña y estado de admin actualizados a admin123 y activo=1.")
