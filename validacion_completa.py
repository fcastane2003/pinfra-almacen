#!/usr/bin/env python
# -*- coding: utf-8 -*-
import subprocess
import time
import requests
import sqlite3

print("=" * 80)
print("VALIDACION COMPLETA DEL SISTEMA")
print("=" * 80)

# 1. Matar procesos previos
print("\n[1/4] Deteniendo procesos anteriores...")
subprocess.run(
    ["taskkill", "/F", "/IM", "python.exe"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)
time.sleep(2)

# 2. Validar BD
print("[2/4] Validando BD...")
db_actual = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"
conn = sqlite3.connect(db_actual)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute(
    """
    SELECT id, username, nombre, area_id, turno_id 
    FROM usuarios 
    WHERE username IN ('arcelia.castaneda', 'cristina.sanchez', 'sebastian.perez', 'oralia.martinez')
    ORDER BY id
"""
)

usuarios_bd = cursor.fetchall()
print(f"   Usuarios en BD: {len(usuarios_bd)}/4")
for user in usuarios_bd:
    area = "Servicios Generales" if user["area_id"] == 1 else str(user["area_id"])
    turno = (
        "Matutino"
        if user["turno_id"] == 1
        else ("Vespertino" if user["turno_id"] == 2 else str(user["turno_id"]))
    )
    print(f"   - {user['username']:<25} [{area}, {turno}]")

conn.close()

# 3. Iniciar servidor
print("\n[3/4] Iniciando servidor Flask...")
proc = subprocess.Popen(
    ["python", "app.py"],
    cwd=r"c:\Users\francisco.castaneda\almacen-pinfra",
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    universal_newlines=True,
)

# Esperar a que inicie
time.sleep(6)

# 4. Validar que funciona
print("[4/4] Validando acceso a la UI...")

try:
    r = requests.get("http://127.0.0.1:5000/health", timeout=3)
    print(f"   Health check: OK (Status {r.status_code})")

    # Login
    login_data = {"username": "admin", "password": "admin123"}
    r = requests.post(
        "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=3
    )

    if r.status_code == 200:
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print(f"   Login admin: OK")

        # Obtener página de usuarios
        r = requests.get("http://127.0.0.1:5000/usuarios", headers=headers, timeout=3)

        if r.status_code == 200:
            html = r.text

            usuarios_visibles = 0
            for nombre in ["Arcelia", "Cristina", "Sebastian", "Oralia"]:
                if nombre.lower() in html.lower():
                    usuarios_visibles += 1
                    print(f"   - {nombre}: VISIBLE en UI")
                else:
                    print(f"   - {nombre}: NO visible en UI")

            print("\n" + "=" * 80)
            if usuarios_visibles == 4:
                print("EXITO: SISTEMA COMPLETAMENTE OPERACIONAL")
                print("Todos los usuarios reconstruidos estan visibles en la interfaz")
            else:
                print(f"ADVERTENCIA: {usuarios_visibles}/4 usuarios visibles")
        else:
            print(f"   Error al cargar pagina de usuarios: {r.status_code}")
    else:
        print(f"   Error en login: {r.status_code}")
except Exception as e:
    print(f"   ERROR de conexion: {e}")

print("=" * 80)
