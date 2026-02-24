#!/usr/bin/env python
"""
Script para obtener un token de prueba y llamar al endpoint PEPS/FIFO
"""
import sys

sys.path.insert(0, "/d:" + "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from app import app, db
from src.models import Usuario

# Dentro del contexto de Flask
with app.app_context():
    # Obtener el primer usuario administrador
    usuario = Usuario.query.first()
    if usuario:
        print(f"Usuario encontrado: {usuario.email}")

        # Generar un token
        from flask_jwt_extended import create_access_token

        token = create_access_token(identity=usuario.id)
        print(f"Token: {token[:50]}...")

        # Hacer la solicitud
        import requests

        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            "http://localhost:5000/api/reportes/analisis-peps-fifo", headers=headers
        )
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Success: {data.get('success')}")
        if data.get("data"):
            print(f"Data items: {len(data.get('data', []))}")
            if len(data["data"]) > 0:
                print(f"Primer producto: {data['data'][0]['nombre']}")
        else:
            print("No hay datos")
    else:
        print("No hay usuarios en la base de datos")
