#!/usr/bin/env python3
"""
Script para probar el endpoint de login simulando exactamente la lógica del endpoint
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from flask import Flask, g
from datetime import datetime, timedelta
from src.models.usuarios import Usuario
from src.models.base import db
from src.config.config import config

def test_login_logic():
    """Probar la lógica exacta del endpoint de login"""
    try:
        # Configurar aplicación
        app = Flask(__name__)
        app.config.from_object(config['development'])

        # Inicializar base de datos
        db.init_app(app)

        with app.app_context():
            print("=== PRUEBA DE LÓGICA DE LOGIN ===")

            # Simular datos de request
            data = {'username': 'admin', 'password': 'admin123'}
            print(f"Datos de entrada: {data}")

            # Paso 1: Buscar usuario
            print("\n1. Buscando usuario...")
            usuario = Usuario.query.filter_by(username=data['username']).first()
            print(f"   Usuario encontrado: {usuario is not None}")

            if not usuario:
                print("   ❌ Usuario no encontrado")
                return False

            print(f"   ✅ Usuario: {usuario.username}")
            print(f"   ✅ Activo: {usuario.activo}")

            # Paso 2: Verificar si está activo
            print("\n2. Verificando estado del usuario...")
            if not usuario.activo:
                print("   ❌ Usuario inactivo")
                return False
            print("   ✅ Usuario activo")

            # Paso 3: Verificar bloqueo temporal
            print("\n3. Verificando bloqueo temporal...")
            if usuario.bloqueado_hasta and usuario.bloqueado_hasta > datetime.utcnow():
                minutos = int((usuario.bloqueado_hasta - datetime.utcnow()).total_seconds() / 60)
                print(f"   ❌ Usuario bloqueado por {minutos} minutos")
                return False
            print("   ✅ Usuario no bloqueado")

            # Paso 4: Verificar contraseña
            print("\n4. Verificando contraseña...")
            password_valida = usuario.verify_password(data['password'])
            print(f"   Resultado verify_password: {password_valida}")

            if not password_valida:
                print("   ❌ Contraseña inválida")
                print(f"   Intentos fallidos actuales: {usuario.intentos_fallidos}")
                return False

            print("   ✅ Contraseña válida")

            # Paso 5: Reset de intentos fallidos
            print("\n5. Reseteando intentos fallidos...")
            usuario.intentos_fallidos = 0
            usuario.bloqueado_hasta = None
            usuario.ultimo_login = datetime.utcnow()
            db.session.commit()
            print("   ✅ Reset completado")

            # Paso 6: Crear tokens (simulado)
            print("\n6. Creando tokens JWT...")
            # Simular creación de tokens
            print("   ✅ Tokens creados (simulado)")

            print("\n=== LOGIN EXITOSO ===")
            return True

    except Exception as e:
        print(f"❌ Error en login: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_login_logic()
    print(f"\nResultado final: {'✅ ÉXITO' if success else '❌ FALLO'}")
    sys.exit(0 if success else 1)