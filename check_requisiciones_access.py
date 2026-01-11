#!/usr/bin/env python
import sqlite3
import json

db_path = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# 1. Verificar roles
print("=== ROLES ===")
cursor.execute("SELECT id, nombre FROM roles")
roles = cursor.fetchall()
roles_dict = {row["id"]: row["nombre"] for row in roles}
for row in roles:
    print(f'  ID: {row["id"]}, Nombre: {row["nombre"]}')

# 2. Verificar usuarios y sus roles
print("\n=== USUARIOS Y ROLES ===")
cursor.execute("SELECT id, username, email, rol_id FROM usuarios LIMIT 20")
usuarios = cursor.fetchall()
for row in usuarios:
    rol_nombre = roles_dict.get(row["rol_id"], "DESCONOCIDO")
    print(f'  {row["username"]} ({row["email"]}) - Rol: {rol_nombre}')

# 3. Contar requisiciones totales
print("\n=== REQUISICIONES ===")
cursor.execute("SELECT COUNT(*) as total FROM requisiciones")
total = cursor.fetchone()["total"]
print(f"  Total requisiciones en BD: {total}")

# 4. Ver requisiciones por solicitante
print("\n=== REQUISICIONES POR USUARIO ===")
cursor.execute(
    """
    SELECT u.username, u.rol_id, COUNT(r.id) as cant
    FROM usuarios u
    LEFT JOIN requisiciones r ON u.id = r.solicitante_id
    GROUP BY u.id
    ORDER BY cant DESC
"""
)
for row in cursor.fetchall():
    rol_nombre = roles_dict.get(row["rol_id"], "DESCONOCIDO")
    print(f'  {row["username"]} ({rol_nombre}): {row["cant"]} requisiciones')

# 5. Verificar específicamente Auxiliares
print("\n=== USUARIOS AUXILIAR ===")
cursor.execute(
    """
    SELECT u.id, u.username, u.email, u.rol_id
    FROM usuarios u
    WHERE u.rol_id IN (SELECT id FROM roles WHERE nombre LIKE '%Auxiliar%')
"""
)
auxiliares = cursor.fetchall()
for row in auxiliares:
    rol_nombre = roles_dict.get(row["rol_id"], "DESCONOCIDO")
    print(
        f'  ID: {row["id"]}, Usuario: {row["username"]}, Email: {row["email"]}, Rol: {rol_nombre}'
    )

# 6. Ver requisiciones de los Auxiliares
print("\n=== REQUISICIONES DE AUXILIARES ===")
cursor.execute(
    """
    SELECT r.id, r.numero, r.solicitante_id, u.username
    FROM requisiciones r
    JOIN usuarios u ON r.solicitante_id = u.id
    WHERE u.rol_id IN (SELECT id FROM roles WHERE nombre LIKE '%Auxiliar%')
"""
)
aux_reqs = cursor.fetchall()
if aux_reqs:
    for row in aux_reqs:
        print(
            f'  REQ ID: {row["id"]}, Número: {row["numero"]}, Usuario: {row["username"]} (ID: {row["solicitante_id"]})'
        )
else:
    print("  No hay requisiciones de Auxiliares")

conn.close()
