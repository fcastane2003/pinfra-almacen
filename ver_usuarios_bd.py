#!/usr/bin/env python
import sqlite3

db_path = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar usuarios y sus contraseñas
print("=== USUARIOS EN BD ===\n")
cursor.execute("SELECT id, username, nombre, email, rol_id FROM usuarios ORDER BY id")
for row in cursor.fetchall():
    print(
        f"ID: {row[0]}, Usuario: {row[1]}, Nombre: {row[2]}, Email: {row[3]}, RolID: {row[4]}"
    )

# Verificar roles
print("\n=== ROLES ===\n")
cursor.execute("SELECT id, nombre FROM roles")
for row in cursor.fetchall():
    print(f"ID: {row[0]}, Nombre: {row[1]}")

conn.close()

print("\n=== CREDENCIALES DE PRUEBA ===")
print("Admin:        admin / PakIPf4@T1Hz")
print("Patricia:     patricia.patricia / PPatricia123")
print("Francisco:    francisco.castaneda / FCastaneda123")
print("Cesar:        cesar.carpio / CCarpio123")
