#!/usr/bin/env python3
"""
Test actual API response structure
"""
from flask_jwt_extended import create_access_token
from app import create_app
from src.models.usuarios import Usuario
import json
import sys

# Suppress logs
import logging

logging.disable(logging.CRITICAL)

app = create_app()
app.logger.disabled = True

with app.app_context():
    usuario = Usuario.query.filter_by(id=2).first()
    if usuario:
        token = create_access_token(identity=usuario.id)

        with app.test_client() as client:
            response = client.get(
                "/api/permisos/permisos-usuario-actual",
                headers={"Authorization": f"Bearer {token}"},
            )
            data = response.get_json()

            # Print keys in the response
            print("Response keys:", list(data.keys()))
            print()
            print("Full response (first 100 lines):")
            print(json.dumps(data, indent=2)[:5000])
