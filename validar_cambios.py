#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3
import requests
import time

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

# Contar usuarios totales
cursor.execute("SELECT COUNT(*) as total FROM usuarios")
total_usuarios = cursor.fetchone()["total"]
print(f"   Total de usuarios en BD: {total_usuarios}")

# Verificar los 4 usuarios específicos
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
    print(
        f"   ✓ {user['username']:<25} | Área: {user['area_id']}, Turno: {user['turno_id']}"
    )

conn.close()

# 2. Verificar si Flask está corriendo
print("\n2. ESTADO DEL SERVIDOR FLASK:")
print("-" * 80)

try:
    response = requests.get("http://127.0.0.1:5000/", timeout=2)
    print(f"   ✓ Servidor está ACTIVO (Status: {response.status_code})")
    flask_activo = True
except requests.exceptions.ConnectionError:
    print(f"   ✗ Servidor NO está corriendo")
    flask_activo = False
except Exception as e:
    print(f"   ✗ Error al conectar: {str(e)}")
    flask_activo = False

# 3. Si el servidor no está, intentar iniciarlo
if not flask_activo:
    print("\n3. INICIANDO SERVIDOR FLASK...")
    print("-" * 80)

    # Matar procesos Python previos
    subprocess.run(
        ["taskkill", "/F", "/IM", "python.exe"],
        capture_output=True,
        stderr=subprocess.DEVNULL,
    )
    time.sleep(2)

    print("   Iniciando aplicación...")
    # Iniciar en background
    subprocess.Popen(
        ["python", "app.py"], cwd=r"c:\Users\francisco.castaneda\almacen-pinfra"
    )

    # Esperar a que inicie
    time.sleep(5)

    # Verificar que inició
    try:
        response = requests.get("http://127.0.0.1:5000/", timeout=2)
        print(f"   ✓ Servidor iniciado exitosamente (Status: {response.status_code})")
        flask_activo = True
    except:
        print(f"   ✗ No se pudo iniciar el servidor")
        flask_activo = False

# 4. Si el servidor está activo, verificar datos en UI
if flask_activo:
    print("\n4. VERIFICANDO DATOS EN LA APLICACIÓN:")
    print("-" * 80)

    try:
        # Login
        login_data = {"username": "admin", "password": "admin123"}
        r = requests.post(
            "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5
        )

        if r.status_code == 200:
            token = r.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}
            print(f"   ✓ Login exitoso con admin")

            # Obtener lista de usuarios por API si existe
            try:
                r_users = requests.get(
                    "http://127.0.0.1:5000/api/usuarios", headers=headers, timeout=5
                )
                if r_users.status_code == 200:
                    usuarios_api = r_users.json()
                    print(
                        f"   ✓ API de usuarios responde: {len(usuarios_api)} usuarios"
                    )

                    # Buscar nuestros usuarios
                    for user_data in usuarios_api:
                        if user_data.get("username") in [
                            "arcelia.castaneda",
                            "cristina.sanchez",
                            "sebastian.perez",
                            "oralia.martinez",
                        ]:
                            print(f"   ✓ {user_data['username']} está visible en API")
            except:
                print(f"   ℹ API de usuarios no disponible")

            # Verificar acceso a módulo de usuarios
            try:
                r_users_page = requests.get(
                    "http://127.0.0.1:5000/usuarios", headers=headers, timeout=5
                )
                if r_users_page.status_code == 200:
                    print(f"   ✓ Página de usuarios carga correctamente")

                    # Buscar referencias a los usuarios en HTML
                    html = r_users_page.text
                    usuarios_check = ["Arcelia", "Cristina", "Sebastian", "Oralia"]
                    usuarios_encontrados_html = 0

                    for nombre in usuarios_check:
                        if nombre.lower() in html.lower():
                            usuarios_encontrados_html += 1
                            print(f"   ✓ '{nombre}' encontrado en HTML")

                    if usuarios_encontrados_html == 4:
                        print(f"\n   ✓✓✓ TODOS LOS USUARIOS ESTÁN VISIBLES EN LA UI")
                    else:
                        print(
                            f"\n   ⚠ Solo {usuarios_encontrados_html}/4 usuarios visibles en UI"
                        )
            except Exception as e:
                print(f"   ✗ Error al acceder a página de usuarios: {str(e)}")
        else:
            print(f"   ✗ Fallo en login: {r.status_code}")
    except Exception as e:
        print(f"   ✗ Error de conexión: {str(e)}")
else:
    print("\n4. NO SE PUDO VERIFICAR LA UI (Servidor no accesible)")

print("\n" + "=" * 80)
print("VALIDACIÓN COMPLETADA")
print("=" * 80)
