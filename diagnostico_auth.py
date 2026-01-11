#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
DIAGNÓSTICO DE AUTENTICACIÓN
"""

import requests
import sqlite3
from pathlib import Path

print("\n[DIAGNÓSTICO DE AUTENTICACIÓN]")
print("=" * 80)

# 1. Verificar si BD existe
print("\n[1] Verificando base de datos...")
bd_path = Path("instance/almacen.db")

if not bd_path.exists():
    print("  ❌ BD NO EXISTE")
    print("  El servidor necesita recrearla...")
else:
    print(f"  ✓ BD existe: {bd_path.stat().st_size} bytes")

    # Contar usuarios
    try:
        conn = sqlite3.connect(bd_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM usuarios;")
        count = cursor.fetchone()[0]
        print(f"  ✓ Usuarios en BD: {count}")

        # Listar usuarios
        cursor.execute("SELECT username, email FROM usuarios LIMIT 5;")
        usuarios = cursor.fetchall()
        print(f"\n  Usuarios disponibles:")
        for user, email in usuarios:
            print(f"    • {user} ({email})")

        conn.close()
    except Exception as e:
        print(f"  ❌ Error consultando BD: {e}")

# 2. Verificar si Flask responde
print("\n[2] Verificando servidor Flask...")

try:
    r = requests.get("http://127.0.0.1:5000/", timeout=2)
    print(f"  ✓ Servidor responde (Status: {r.status_code})")
except Exception as e:
    print(f"  ❌ Servidor NO responde: {e}")
    print(f"\n  Solución: Ejecuta en otra terminal:")
    print(f"    cd c:\\Users\\francisco.castaneda\\almacen-pinfra")
    print(f"    python app.py")

# 3. Probar login
print("\n[3] Probando autenticación...")

try:
    login_data = {"username": "admin", "password": "admin123"}
    r = requests.post(
        "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5
    )

    print(f"  Status: {r.status_code}")

    if r.status_code == 200:
        print(f"  ✓ Login exitoso!")
        token = r.json().get("access_token")
        print(f"  ✓ Token generado: {token[:20]}...")
    else:
        print(f"  ❌ Error de autenticación")
        print(f"  Respuesta: {r.text[:200]}")

except Exception as e:
    print(f"  ❌ Error: {e}")

print("\n" + "=" * 80)
