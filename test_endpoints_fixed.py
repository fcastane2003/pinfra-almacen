#!/usr/bin/env python
# -*- coding: utf-8 -*-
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
        print("No hay usuarios en la BD para generar JWT")
        sys.exit(1)

    # Crear JWT token
    from flask_jwt_extended import create_access_token

    token = create_access_token(identity=str(usuario.id))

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

    print("\nTesteando nuevos endpoints:")
    print("=" * 60)

    success_count = 0
    fail_count = 0

    for endpoint in endpoints:
        try:
            response = client.get(endpoint, headers=headers)

            if response.status_code == 200:
                data = response.get_json()
                print(f"OK {endpoint:<50} -> 200")
                success_count += 1
                # Verificar que tiene datos
                if data and isinstance(data, dict) and len(data) > 0:
                    print(f"   Datos: {list(data.keys())[:5]}")
            else:
                print(f"FAIL {endpoint:<50} -> {response.status_code}")
                fail_count += 1
                if response.status_code != 404:
                    print(f"   Error: {response.get_json()}")
        except Exception as e:
            print(f"ERROR {endpoint:<50} -> {str(e)}")
            fail_count += 1

    print("=" * 60)
    print(f"Resultados: {success_count} OK, {fail_count} FAIL")
