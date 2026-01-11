#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
INICIALIZAR SISTEMA COMPLETO
"""

import os
import sys
from pathlib import Path

# Ensure we're in the right directory
os.chdir(r"c:\Users\francisco.castaneda\almacen-pinfra")
sys.path.insert(0, os.getcwd())

print("\n" + "=" * 80)
print("INICIALIZANDO SISTEMA ALMACÉN PINFRA")
print("=" * 80 + "\n")

# Step 1: Import app and create database
print("[1] Creando estructura de base de datos...")
try:
    from app import app, db

    with app.app_context():
        db.create_all()
    print("    ✓ Tablas de BD creadas\n")
except Exception as e:
    print(f"    ✗ Error: {e}\n")
    sys.exit(1)

# Step 2: Initialize data
print("[2] Inicializando datos del sistema...")
try:
    from src.models import Usuario, Rol, Area, Turno
    from werkzeug.security import generate_password_hash

    with app.app_context():
        # Create roles
        roles = [
            ("ADMIN", "Administrador"),
            ("COORD", "Coordinador"),
            ("SUPER", "Supervisor"),
            ("ALMAC", "Almacenero"),
            ("USER", "Usuario"),
        ]

        for cod, nom in roles:
            if not Rol.query.filter_by(codigo=cod).first():
                db.session.add(Rol(codigo=cod, nombre=nom))

        db.session.commit()
        print("    ✓ Roles creados")

        # Create admin user
        admin_role = Rol.query.filter_by(codigo="ADMIN").first()
        if not Usuario.query.filter_by(username="admin").first():
            admin = Usuario(
                codigo="USR-001",
                nombre="Administrador",
                email="admin@pinfra.com",
                username="admin",
                password_hash=generate_password_hash("admin123"),
                rol=admin_role,
                activo=True,
            )
            db.session.add(admin)
            db.session.commit()
            print("    ✓ Usuario admin creado (admin/admin123)")
        else:
            print("    ✓ Usuario admin ya existe")

except Exception as e:
    print(f"    ✗ Error: {e}\n")
    import traceback

    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)
print("✓ INICIALIZACIÓN COMPLETADA")
print("=" * 80)
print("\nAhora puedes:")
print("  1. Iniciar el servidor: python app.py")
print("  2. Acceder a: http://localhost:5000")
print("  3. Login: admin / admin123")
