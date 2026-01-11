#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test del endpoint de trazabilidad - Version final
"""
from app import app, db
from src.models import Usuario
import requests
import sys

sys.stdout.reconfigure(encoding="utf-8")

# Generar token válido
with app.app_context():
    from flask_jwt_extended import create_access_token

    admin = db.session.query(Usuario).filter(Usuario.username == "admin").first()
    token = create_access_token(identity=str(admin.id))

print("[*] Token generado correctamente\n")

# Ahora probamos el endpoint de trazabilidad
headers = {"Authorization": f"Bearer {token}"}

print("[*] Probando endpoint de trazabilidad para producto 65...\n")

try:
    response = requests.get(
        "http://localhost:5000/api/inventario/trazabilidad/resumen/65",
        headers=headers,
        timeout=10,
    )

    if response.status_code == 200:
        data = response.json()
        print("[OK] RESPUESTA DEL ENDPOINT:\n")

        print("\n[INFO] ULTIMAS 5 SALIDAS:")
        print("=" * 100)

        salidas = data.get("salidas_recientes", [])

        if salidas:
            for i, salida in enumerate(salidas, 1):
                print(f"\n{i}. Requisicion: {salida.get('numero_requisicion', 'N/A')}")
                print(f"   Fecha: {salida.get('fecha', 'N/A')}")
                print(f"   Usuario: {salida.get('usuario', 'N/A')}")
                print(f"   Cantidad: {salida.get('cantidad', 'N/A')}")
                print(f"   Lote: {salida.get('numero_lote', 'N/A')}")
        else:
            print("No hay salidas registradas")

    else:
        print(f"[!] Error {response.status_code}: {response.text}")

except Exception as e:
    print(f"[!] Error de conexion: {e}")
