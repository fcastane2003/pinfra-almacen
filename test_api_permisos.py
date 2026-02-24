#!/usr/bin/env python3
"""Test script para validar API de permisos"""
import requests
import json
from app import app, db
from src.models.usuario import Usuario

# Crear contexto de aplicación
with app.app_context():
    # 1. Obtener usuario de prueba
    print("[1] Getting test user...")
    usuario = Usuario.query.filter_by(username="cesar").first()
    if not usuario:
        print("ERROR: Usuario 'cesar' no encontrado")
        exit(1)
    print(
        f"    Usuario encontrado: {usuario.nombre} (ID: {usuario.id}, rol: {usuario.rol_obj.nombre})"
    )

    # 2. Obtener token
    print("\n[2] Getting access token...")
    login_response = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "cesar", "password": "Cesar123456"},
    )
    print(f"    Login status: {login_response.status_code}")

    if login_response.status_code != 200:
        print(f"    ERROR: {login_response.json()}")
        exit(1)

    access_token = login_response.json()["access_token"]
    print(f"    Token obtenido: {access_token[:50]}...")

    # 3. Llamar al endpoint de permisos
    print("\n[3] Calling /api/permisos/permisos-usuario-actual...")
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    permisos_response = requests.get(
        "http://localhost:5000/api/permisos/permisos-usuario-actual", headers=headers
    )

    print(f"    Status code: {permisos_response.status_code}")
    print(f"    Content-Type: {permisos_response.headers.get('Content-Type')}")

    # 4. Procesar respuesta
    try:
        data = permisos_response.json()
        print("\n[4] API Response Structure:")
        print(f"    Keys: {list(data.keys())}")

        if "error" in data:
            print(f"    ERROR: {data['error']}")
        else:
            print(f"\n    Usuario: {data.get('usuario', {})}")

            if "matriz" in data:
                print(f"\n    Matriz modules: {list(data['matriz'].keys())}")

                # Mostrar permisos de ORDENESCOMPRA como ejemplo
                if "ordenes_compra" in data["matriz"]:
                    oc = data["matriz"]["ordenes_compra"]
                    print(f"\n    ordenes_compra permisos:")
                    for accion, permitido in oc["permisos"].items():
                        symbol = "✓" if permitido else "—"
                        print(f"      {symbol} {accion}: {permitido}")
            else:
                print("    ERROR: 'matriz' key not found in response")

        print("\n[5] Full response:")
        print(json.dumps(data, indent=2, default=str))

    except json.JSONDecodeError as e:
        print(f"    ERROR decoding JSON: {e}")
        print(f"    Raw response: {permisos_response.text}")
