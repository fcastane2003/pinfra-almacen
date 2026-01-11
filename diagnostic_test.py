#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Diagnostico simple del servidor y base de datos
"""

import sys
import sqlite3
from pathlib import Path

# Verificar que la BD existe
db_path = Path(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
print(f"DB path: {db_path}")
print(f"DB exists: {db_path.exists()}")

if db_path.exists():
    try:
        # Conectar a la BD
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # Verificar tablas básicas
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' LIMIT 5")
        tables = cursor.fetchall()
        print(f"\nTablas en la BD: {len(tables)}")
        for (table,) in tables:
            print(f"  - {table}")

        # Verificar usuario de test
        cursor.execute(
            "SELECT id, username, rol_id FROM usuarios WHERE username = 'francisco.castaneda'"
        )
        user = cursor.fetchone()
        if user:
            print(f"\nUsuario encontrado:")
            print(f"  - ID: {user[0]}")
            print(f"  - Username: {user[1]}")
            print(f"  - Rol ID: {user[2]}")
        else:
            print("\nUsuario 'francisco.castaneda' NO encontrado")

        conn.close()
        print("\n[OK] Base de datos operativa")
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        sys.exit(1)
else:
    print("[ERROR] Base de datos no encontrada")
    sys.exit(1)

# Ahora intentar un test simple sin requests
print("\n" + "=" * 60)
print("Intentando import de app...")

try:
    from app import app

    print("[OK] App importada correctamente")

    # Usar test client de Flask
    with app.test_client() as client:
        print("\n[TEST] Login...")
        resp = client.post(
            "/api/auth/login",
            json={"usuario": "francisco.castaneda", "contrasena": "francisco123456"},
        )
        print(f"Status: {resp.status_code}")
        data = resp.get_json()
        if "token" in data:
            print("[OK] Token recibido")
            print(f"Has 2FA: {'2fa_required' in data}")
        else:
            print(f"[ERROR] {data}")

except Exception as e:
    print(f"[ERROR] {str(e)}")
    import traceback

    traceback.print_exc()
    sys.exit(1)

print("\n[OK] Test completado")
