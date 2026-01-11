#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar credenciales y usuarios en la BD
"""

from app import db
from src.models.usuario import Usuario

# Listar usuarios
users = Usuario.query.all()
print("Usuarios en la BD:")
for u in users:
    print(f"  - {u.username} (ID: {u.id}, Rol: {u.rol_id})")

# Intentar password conocida
print("\n\nProbando contraseñas conocidas para francisco.castaneda:")

# Primero setup del contexto
with app.app_context():
    user = Usuario.query.filter_by(username="francisco.castaneda").first()
    if user:
        print(f"Usuario encontrado: {user.username}")
        print(f"ID: {user.id}")
        print(f"Rol: {user.rol_id}")

        # Probar contraseña
        passwords_to_try = [
            "francisco123456",
            "123456",
            "password",
            "admin",
            "Francisco@123",
        ]

        for pwd in passwords_to_try:
            if user.check_password(pwd):
                print(f"[OK] Contraseña correcta: {pwd}")
                break
        else:
            print("[FAIL] Ninguna contraseña coincide")
    else:
        print("[ERROR] Usuario no encontrado")
