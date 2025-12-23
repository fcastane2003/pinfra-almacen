#!/usr/bin/env python3
"""
Script para probar el endpoint de login con logging detallado
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from flask import Flask, request, jsonify
from src.models.usuarios import Usuario
from src.models.base import db
from src.config.config import config

def test_login_with_debug():
    """Probar login con debug detallado"""
    try:
        # Configurar aplicación
        app = Flask(__name__)
        app.config.from_object(config['development'])

        # Inicializar base de datos
        db.init_app(app)

        with app.app_context():
            print("=== DEBUG LOGIN ===")

            # Simular request data
            data = {'username': 'admin', 'password': 'admin123'}
            print(f"Input data: {data}")

            # Paso 1: Buscar usuario
            print("\n1. Buscando usuario...")
            usuario = Usuario.query.filter_by(username=data['username']).first()
            print(f"   Query result: {usuario}")
            print(f"   Usuario encontrado: {usuario is not None}")

            if not usuario:
                print("   ❌ Usuario no encontrado - retornaría 401")
                return

            print(f"   ✅ Usuario: {usuario.username}")
            print(f"   ✅ Usuario.activo: {usuario.activo}")
            print(f"   ✅ Usuario.password_hash type: {type(usuario.password_hash)}")
            print(f"   ✅ Usuario.password_hash length: {len(usuario.password_hash) if usuario.password_hash else 0}")

            # Paso 2: Verificar si está activo
            print("\n2. Verificando estado del usuario...")
            if not usuario.activo:
                print("   ❌ Usuario inactivo - retornaría 401")
                return
            print("   ✅ Usuario activo")

            # Paso 3: Verificar bloqueo temporal
            print("\n3. Verificando bloqueo temporal...")
            from datetime import datetime
            if usuario.bloqueado_hasta and usuario.bloqueado_hasta > datetime.utcnow():
                print("   ❌ Usuario bloqueado - retornaría 401")
                return
            print("   ✅ Usuario no bloqueado")

            # Paso 4: Verificar contraseña
            print("\n4. Verificando contraseña...")
            password = data['password']
            print(f"   Password a verificar: '{password}'")
            print(f"   Password encode utf-8: {password.encode('utf-8')}")

            try:
                result = usuario.verify_password(password)
                print(f"   verify_password result: {result}")
                print(f"   verify_password type: {type(result)}")
            except Exception as e:
                print(f"   ❌ Error en verify_password: {e}")
                import traceback
                traceback.print_exc()
                return

            if not result:
                print("   ❌ Contraseña inválida - retornaría 401")
                return

            print("   ✅ Contraseña válida")
            print("\n=== LOGIN DEBERÍA SER EXITOSO ===")

    except Exception as e:
        print(f"❌ Error general: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_login_with_debug()