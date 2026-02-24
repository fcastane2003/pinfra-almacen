#!/usr/bin/env python
"""Detailed diagnostics for the API error"""

import json
import sys
import traceback
from flask_jwt_extended import create_access_token
from app import create_app
from src.models.usuarios import Usuario
from src.services.permission_matrix_service import MatrizPermisosService


def test_service():
    """Test the service directly"""

    print("[*] Testing MatrizPermisosService...")

    # Test DESCRIPCIONES_MODULOS
    mods = MatrizPermisosService.DESCRIPCIONES_MODULOS
    print(f"[OK] DESCRIPCIONES_MODULOS has {len(mods)} modules:")
    for modulo in mods:
        print(f"   - {modulo}")

    print()


def test_endpoint_step_by_step():
    """Test endpoint with detailed error tracking"""

    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        # Step 1: Get user
        print("[1] Getting user...")
        usuario = Usuario.query.filter_by(id=2).first()
        if not usuario:
            print("   ERROR: Usuario not found")
            return False
        print(f"   OK: Usuario: {usuario.nombre}")

        # Step 2: Create token
        print("[2] Creating token...")
        token = create_access_token(identity=usuario.id)
        print(f"   OK: Token created")

        # Step 3: Check rol object
        print("[3] Checking rol object...")
        if not usuario.rol_obj:
            print("   ERROR: Usuario has no rol_obj")
            return False
        print(f"   OK: Rol: {usuario.rol_obj.nombre}")

        # Step 4: Make request
        print("[4] Making API request...")

        with app.test_client() as client:
            try:
                response = client.get(
                    "/api/permisos/permisos-usuario-actual",
                    headers={"Authorization": f"Bearer {token}"},
                )

                print(f"   Status: {response.status_code}")

                # Try to get data
                try:
                    data = response.get_json()
                    print(f"   Response type: {type(data)}")

                    if data:
                        print(f"   Response keys: {list(data.keys())}")

                        # Show first 500 chars
                        resp_str = json.dumps(data, indent=2)
                        print(f"\n   First 1000 chars:")
                        print(f"   {resp_str[:1000]}")

                        if response.status_code != 200:
                            print(f"\n   ERROR RESPONSE:")
                            print(f"   {json.dumps(data, indent=2)}")
                    else:
                        print(f"   WARNING: No JSON data returned")
                        print(f"   Raw response text: {response.data}")

                except Exception as json_err:
                    print(f"   ERROR Failed to parse JSON: {json_err}")
                    print(f"   Raw data: {response.data[:500]}")

            except Exception as e:
                print(f"   ERROR Request failed: {type(e).__name__}: {e}")
                traceback.print_exc()
                return False

        return response.status_code == 200


if __name__ == "__main__":
    print("=" * 60)
    print("MATRIZ PERMISOS API - DETAILED DIAGNOSTICS")
    print("=" * 60)
    print()

    try:
        test_service()
        print()
        success = test_endpoint_step_by_step()

        if success:
            print("\n[SUCCESS] Endpoint working!")
        else:
            print("\n[FAILED] Endpoint not working")

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        traceback.print_exc()
