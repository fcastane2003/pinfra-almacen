#!/usr/bin/env python3
"""
Quick test to see API JSON response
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
    usuario = Usuario.query.filter_by(id=2).first()  # Cesar Carpio
    if usuario:
        token = create_access_token(identity=usuario.id)

        with app.test_client() as client:
            response = client.get(
                "/api/permisos/permisos-usuario-actual",
                headers={"Authorization": f"Bearer {token}"},
            )
            data = response.get_json()

            # Print requisiciones structure
            print("=" * 60)
            print("REQUISICIONES MODULE STRUCTURE:")
            print("=" * 60)
            print(json.dumps(data["matriz"]["requisiciones"], indent=2))
