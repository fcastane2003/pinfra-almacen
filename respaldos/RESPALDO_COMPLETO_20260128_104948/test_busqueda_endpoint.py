#!/usr/bin/env python3
"""
Script para pruebar el endpoint de búsqueda
"""
import os
import sys
import requests
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Simular una sesión autenticada
from src.models import db, Usuario
from app import create_app

app = create_app("development")

with app.app_context():
    # Buscar un usuario
    usuario = Usuario.query.first()
    if usuario:
        print(f"Usuario encontrado: {usuario.username}")

        # Crear token
        from flask_jwt_extended import create_access_token

        token = create_access_token(identity=usuario.id)

        # Hacer petición con token
        headers = {"Authorization": f"Bearer {token}"}

        # Prueba 1: Búsqueda simple
        print("\n" + "=" * 80)
        print("PRUEBA 1: Búsqueda por número de requisición")
        print("=" * 80)

        try:
            response = requests.get(
                "http://localhost:5000/api/requisiciones/busqueda/requisiciones?texto=REQ-061025-001",
                headers=headers,
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
        except Exception as e:
            print(f"Error: {e}")

        # Prueba 2: Búsqueda vacía
        print("\n" + "=" * 80)
        print("PRUEBA 2: Sin parámetros")
        print("=" * 80)

        try:
            response = requests.get(
                "http://localhost:5000/api/requisiciones/busqueda/requisiciones",
                headers=headers,
            )
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
        except Exception as e:
            print(f"Error: {e}")
    else:
        print("No se encontró ningún usuario")
