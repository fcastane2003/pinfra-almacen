#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, ".")

from app import create_app
from src.models.usuarios import Usuario
import json

app = create_app()

with app.app_context():
    print("\n" + "=" * 60)
    print("SIMULACION DE LOGIN ADMIN - VERIFICAR ROL")
    print("=" * 60)

    # Obtener usuario admin
    admin = Usuario.query.filter_by(username="admin").first()

    if not admin:
        print("[ERROR] Usuario admin no encontrado")
        sys.exit(1)

    print(f"\n1. Usuario admin en BD:")
    print(f"   ID: {admin.id}")
    print(f"   Username: {admin.username}")
    print(f"   Nombre: {admin.nombre}")
    print(f"   Rol ID: {admin.rol_id}")

    # Acceder a rol_obj como lo hace auth.py
    if admin.rol_obj:
        print(f"   Rol Nombre (rol_obj): {admin.rol_obj.nombre}")
        print(f"   Rol Codigo: {admin.rol_obj.codigo}")
    else:
        print(f"   [ERROR] admin.rol_obj es None")

    # Simular respuesta de login
    print(f"\n2. Respuesta de login (como se enviaria al cliente):")
    login_response = {
        "access_token": "TOKEN_JWT_AQUI",
        "refresh_token": "REFRESH_TOKEN_AQUI",
        "usuario": {
            "id": admin.id,
            "codigo": admin.codigo,
            "nombre": admin.nombre,
            "username": admin.username,
            "rol": admin.rol_obj.nombre if admin.rol_obj else None,
            "email": admin.email,
        },
    }

    print(f"   {json.dumps(login_response, indent=6, ensure_ascii=False)}")

    print(f"\n3. Verificacion final:")
    if login_response["usuario"]["rol"] == "Administrador":
        print(f"   [OK] El admin recibirá rol='Administrador' en la respuesta de login")
        print(f"   [OK] modulos-control.js mostrará todos los modulos")
        print(f"\n[OK] LOGIN SETUP COMPLETADO - LISTO PARA PROBAR")
    else:
        print(f"   [ERROR] El rol es: {login_response['usuario']['rol']}")
