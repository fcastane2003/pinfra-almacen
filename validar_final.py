#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3
import requests

db_actual = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"

print("=" * 80)
print("VALIDACION DE CAMBIOS Y ESTADO DEL SISTEMA")
print("=" * 80)

# 1. Verificar BD actual
print("\n1. ESTADO DE LA BASE DE DATOS:")
print("-" * 80)

conn = sqlite3.connect(db_actual)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) as total FROM usuarios")
total_usuarios = cursor.fetchone()["total"]
print(f"   Total de usuarios en BD: {total_usuarios}")

cursor.execute(
    """
    SELECT id, username, nombre, area_id, turno_id 
    FROM usuarios 
    WHERE username IN ('arcelia.castaneda', 'cristina.sanchez', 'sebastian.perez', 'oralia.martinez')
    ORDER BY id
"""
)

usuarios_encontrados = cursor.fetchall()
print(f"   Usuarios buscados encontrados: {len(usuarios_encontrados)}/4")

for user in usuarios_encontrados:
    area_val = user["area_id"] if user["area_id"] else "NULL"
    turno_val = user["turno_id"] if user["turno_id"] else "NULL"
    print(f"   OK {user['username']:<25} | Area: {area_val}, Turno: {turno_val}")

conn.close()

# 2. Verificar si Flask está corriendo
print("\n2. ESTADO DEL SERVIDOR FLASK:")
print("-" * 80)

try:
    response = requests.get("http://127.0.0.1:5000/", timeout=2)
    print(f"   OK Servidor ACTIVO (Status: {response.status_code})")
    flask_activo = True
except:
    print(f"   ERROR Servidor NO activo")
    flask_activo = False

# 3. Si el servidor está activo, verificar datos en UI
if flask_activo:
    print("\n3. VERIFICANDO DATOS EN LA APLICACION:")
    print("-" * 80)

    try:
        login_data = {"username": "admin", "password": "admin123"}
        r = requests.post(
            "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5
        )

        if r.status_code == 200:
            token = r.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print(f"   OK Login exitoso con admin")

            try:
                r_users_page = requests.get(
                    "http://127.0.0.1:5000/usuarios", headers=headers, timeout=5
                )
                if r_users_page.status_code == 200:
                    print(f"   OK Pagina de usuarios carga")

                    html = r_users_page.text
                    usuarios_check = ["Arcelia", "Cristina", "Sebastian", "Oralia"]
                    usuarios_encontrados_html = 0

                    for nombre in usuarios_check:
                        if nombre.lower() in html.lower():
                            usuarios_encontrados_html += 1
                            print(f"   OK '{nombre}' encontrado en UI")

                    if usuarios_encontrados_html == 4:
                        print(f"\n   ==========================================")
                        print(f"   EXITO: TODOS LOS USUARIOS VISIBLES EN LA UI")
                        print(f"   ==========================================")
                    else:
                        print(
                            f"\n   ADVERTENCIA: Solo {usuarios_encontrados_html}/4 visibles"
                        )
            except Exception as e:
                print(f"   ERROR al verificar UI: {e}")
        else:
            print(f"   ERROR Fallo en login: {r.status_code}")
    except Exception as e:
        print(f"   ERROR Conexion fallida: {e}")
else:
    print("\n3. NO SE PUDO VERIFICAR LA UI (Servidor no accesible)")

print("\n" + "=" * 80)
print("VALIDACION COMPLETADA")
print("=" * 80)
