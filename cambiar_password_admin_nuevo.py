#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para cambiar la contraseña del usuario administrador
"""

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models.usuarios import Usuario
from src.models import db
from werkzeug.security import generate_password_hash

app = create_app()


def cambiar_contrasena_admin():
    """Cambiar contraseña del usuario administrador"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("CAMBIO DE CONTRASEÑA DEL ADMINISTRADOR")
        print("=" * 80 + "\n")

        # Nueva contraseña
        nueva_contrasena = "Pak!Pf4_@_T1#Oz"

        # Buscar usuario admin
        usuario = Usuario.query.filter_by(username="admin").first()

        if not usuario:
            print("[ERROR] Usuario 'admin' no encontrado")
            return False

        print(f"[*] Usuario encontrado: {usuario.username}")
        print(f"[*] Nueva contraseña: {nueva_contrasena}")

        # Cambiar contraseña (werkzeug maneja el hash automáticamente)
        usuario.set_password(nueva_contrasena)

        db.session.commit()

        print(f"\n[OK] Contraseña actualizada correctamente")
        print(f"[OK] Usuario: {usuario.username}")
        print(f"[OK] Contraseña: {nueva_contrasena}")

        return True


if __name__ == "__main__":
    try:
        if cambiar_contrasena_admin():
            print("\n[OK] CAMBIO DE CONTRASEÑA EXITOSO\n")
            sys.exit(0)
        else:
            print("\n[ERROR] FALLO AL CAMBIAR CONTRASEÑA\n")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {str(e)}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)
