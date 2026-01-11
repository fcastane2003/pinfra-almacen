#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Obtener token del usuario admin
"""
from app import app, db
from src.models import Usuario
import sys

sys.stdout.reconfigure(encoding="utf-8")

with app.app_context():
    # Ver qué usuarios existen
    usuarios = db.session.query(Usuario).filter(Usuario.rol_id <= 3).all()

    print("[*] Usuarios disponibles:")
    for u in usuarios:
        print(f"   - {u.username} ({u.nombre}, ROL: {u.rol_id})")

    if usuarios:
        admin = usuarios[0]
        print(f"\n[*] Usando usuario: {admin.username}")

        # Generar token JWT manualmente
        from flask_jwt_extended import create_access_token

        token = create_access_token(identity=admin.id)
        print(f"[OK] Token generado: {token[:50]}...")
