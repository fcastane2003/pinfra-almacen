#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""DIAGNOSTICO DE AUTENTICACION - SIMPLE"""
import requests
import sqlite3
from pathlib import Path
import sys

# Set encoding for Windows
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

print("\n[DIAGNOSTICO DE AUTENTICACION]")
print("=" * 80)

# 1. Check BD
print("\n[1] Verificando base de datos...")
bd_path = Path("instance/almacen_pinfra.db")

if not bd_path.exists():
    print("  [NO] BD NO EXISTE")
else:
    print(f"  [OK] BD existe")
    try:
        conn = sqlite3.connect(bd_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM usuarios;")
        count = cursor.fetchone()[0]
        print(f"  [OK] Usuarios en BD: {count}")
        conn.close()
    except Exception as e:
        print(f"  [ERROR] {e}")

# 2. Check Flask
print("\n[2] Verificando servidor Flask...")
try:
    r = requests.get("http://127.0.0.1:5000/", timeout=2)
    print(f"  [OK] Servidor responde (Status: {r.status_code})")
except Exception as e:
    print(f"  [ERROR] Servidor NO responde: {str(e)[:80]}")

# 3. Test login
print("\n[3] Probando autenticacion...")
try:
    login_data = {"username": "admin", "password": "admin123"}
    r = requests.post(
        "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5
    )
    print(f"  [STATUS] {r.status_code}")

    if r.status_code == 200:
        print(f"  [OK] Login exitoso!")
        token = r.json().get("access_token")
        if token:
            print(f"  [OK] Token generado: {token[:30]}...")
    else:
        print(f"  [ERROR] Error de autenticacion")
        print(f"  Respuesta: {r.text[:100]}")
except Exception as e:
    print(f"  [ERROR] {str(e)[:100]}")

print("\n" + "=" * 80)
