#!/usr/bin/env python
"""Test script para verificar que los nuevos endpoints funcionan"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import app, db
from src.models import Usuario
import json

# Crear app context
with app.app_context():
    # Obtener usuario para JWT
    usuario = Usuario.query.first()

    if not usuario:
        print("❌ No hay usuarios en la BD para generar JWT")
        sys.exit(1)

    # Crear JWT token
    from flask_jwt_extended import create_access_token

    token = create_access_token(identity=usuario.id)

    # Crear test client
    client = app.test_client()

    # Headers con auth
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # Endpoints a testear
    endpoints = [
        "/api/reportes/analisis-financiero",
        "/api/reportes/analisis-fifo",
        "/api/reportes/movimientos-detallado",
        "/api/reportes/ordenes-compra",
        "/api/reportes/ciclo-vida",
        "/api/reportes/cadena-suministro",
        "/api/reportes/resumen-general",
        "/api/reportes/kpis",
    ]

    print("\n📊 Testeando nuevos endpoints:")
    print("=" * 60)

    for endpoint in endpoints:
        try:
            response = client.get(endpoint, headers=headers)

            if response.status_code == 200:
                data = response.get_json()
                print(f"✅ {endpoint:<50} → 200 OK")
                # Verificar que tiene datos
                if data and isinstance(data, dict) and len(data) > 0:
                    print(f"   Datos: {list(data.keys())}")
            else:
                print(f"❌ {endpoint:<50} → {response.status_code}")
                if response.status_code != 404:
                    print(f"   Error: {response.get_json()}")
        except Exception as e:
            print(f"❌ {endpoint:<50} → Exception: {str(e)}")

    print("=" * 60)
