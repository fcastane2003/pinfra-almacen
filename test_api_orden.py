#!/usr/bin/env python3
"""Simular llamada a la API /requisiciones"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import app, db
from src.models.requisiciones import Requisicion
from flask_jwt_extended import create_access_token
import json

with app.app_context():
    # Crear token para usuario admin
    access_token = create_access_token(identity=1)  # ID 1 es generalmente el admin

    # Simular la llamada a la API
    with app.test_client() as client:
        headers = {"Authorization": f"Bearer {access_token}"}

        response = client.get(
            "/api/requisiciones/requisiciones?page=1&per_page=6", headers=headers
        )

        if response.status_code == 200:
            data = response.get_json()
            print("JSON RESPONSE FROM API:")
            print("=" * 70)
            print(json.dumps(data, indent=2, default=str)[:2000])
            print("...")

            # Ver solo los IDs
            print("\nORDER OF REQUISICIONES IN RESPONSE:")
            print("-" * 70)
            if "data" in data:
                for i, req in enumerate(data["data"][:6]):
                    print(
                        f"{i+1}. ID: {req.get('id', 'N/A'):3d} | Numero: {req.get('numero', 'N/A')}"
                    )
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
