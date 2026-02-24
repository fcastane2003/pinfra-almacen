#!/usr/bin/env python
"""Test API endpoint for permission matrix"""

import json
import sys
from flask_jwt_extended import create_access_token
from app import create_app
from src.models.usuarios import Usuario


def test_permisos_endpoint():
    """Test the permisos-usuario-actual endpoint"""

    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        # Get test user (Cesar Carpio, ID=2)
        usuario = Usuario.query.filter_by(id=2).first()

        if not usuario:
            print("ERROR: Usuario con ID 2 no encontrado")
            return False

        print(f"✓ Usuario encontrado: {usuario.nombre}")

        # Create token
        token = create_access_token(identity=usuario.id)

        # Make API request
        with app.test_client() as client:
            response = client.get(
                "/api/permisos/permisos-usuario-actual",
                headers={"Authorization": f"Bearer {token}"},
            )

            # Check status
            if response.status_code != 200:
                print(f"ERROR: Status code {response.status_code}")
                return False

            print(f"✓ Status: {response.status_code}")

            # Get JSON data
            data = response.get_json()

            # Check response structure
            print(f"\n📋 Response keys: {list(data.keys())}")

            # Check for required keys
            required_keys = ["usuario", "matriz", "timestamp"]
            missing_keys = [k for k in required_keys if k not in data]

            if missing_keys:
                print(f"❌ MISSING KEYS: {missing_keys}")
                print(f"\n Full response (first 2000 chars):")
                print(json.dumps(data, indent=2)[:2000])
                return False

            print(f"✓ All required keys present")

            # Check usuario
            usuario_data = data.get("usuario", {})
            print(
                f"\n👤 Usuario: {usuario_data.get('nombre')} (ID: {usuario_data.get('id')})"
            )
            print(f"   Rol: {usuario_data.get('rol')}")

            # Check matriz
            matriz = data.get("matriz", {})
            print(f"\n📊 Matriz permisos:")

            for modulo, acciones in matriz.items():
                num_acciones = len(acciones)
                print(f"   {modulo}: {num_acciones} acciones")

                # Show first 3 acciones
                for accion, permitido in list(acciones.items())[:3]:
                    marca = "✓" if permitido else "✗"
                    print(f"      {marca} {accion}")

                if num_acciones > 3:
                    print(f"      ... y {num_acciones - 3} más")

            print(f"\n✅ SUCCESS: Endpoint working correctly")
            return True


if __name__ == "__main__":
    try:
        success = test_permisos_endpoint()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"❌ EXCEPTION: {type(e).__name__}")
        print(f"   {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
