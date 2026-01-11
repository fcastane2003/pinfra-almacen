#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para cambiar la contraseña del administrador
"""

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models import db, Usuario
import bcrypt


def hash_password(password):
    """Hashear contraseña con bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


app = create_app()

with app.app_context():
    # Buscar usuario admin
    admin = Usuario.query.filter_by(username="admin").first()

    if not admin:
        print("[ERROR] Usuario admin no encontrado")
        sys.exit(1)

    # Nueva contraseña
    nueva_pass = "Pak!Pf4_@_T1#Oz"

    print(f"[*] Cambiando contraseña del usuario: {admin.username}")
    print(f"[*] Nueva contraseña: {nueva_pass}")

    # Hashear y guardar
    admin.password_hash = hash_password(nueva_pass)
    db.session.commit()

    print("[OK] Contraseña actualizada correctamente")
    print(f"[OK] Usuario: {admin.username}")
    print(f"[OK] Password hasheado: {admin.password_hash[:50]}...")
