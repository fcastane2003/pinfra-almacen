#!/usr/bin/env python3
"""
Script para verificar las credenciales del usuario admin en la base de datos
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from src.models.usuarios import Usuario
from src.models.base import db
from src.config.config import config

def verificar_admin():
    """Verificar credenciales del usuario admin"""
    try:
        # Configurar aplicación
        from flask import Flask
        app = Flask(__name__)
        app.config.from_object(config['development'])

        # Inicializar base de datos
        db.init_app(app)

        with app.app_context():
            # Buscar usuario admin
            admin = Usuario.query.filter_by(username='admin').first()

            if not admin:
                print("❌ Usuario 'admin' no encontrado en la base de datos")
                return False

            print(f"✅ Usuario encontrado: {admin.username}")
            print(f"   Nombre: {admin.nombre}")
            print(f"   Email: {admin.email}")
            print(f"   Rol: {admin.rol_obj.nombre if admin.rol_obj else 'Sin rol'}")
            print(f"   Password hash: {admin.password_hash[:20]}...")

            # Verificar contraseña
            password_correcta = admin.verify_password('admin123')
            print(f"   Verificación contraseña 'admin123': {'✅ Correcta' if password_correcta else '❌ Incorrecta'}")

            # Probar con contraseña incorrecta
            password_incorrecta = admin.verify_password('wrongpassword')
            print(f"   Verificación contraseña 'wrongpassword': {'❌ Incorrecta (esperado)' if not password_incorrecta else '⚠️  Correcta (inesperado)'}")

            return password_correcta

    except Exception as e:
        print(f"❌ Error verificando admin: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = verificar_admin()
    sys.exit(0 if success else 1)