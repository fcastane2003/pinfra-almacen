#!/usr/bin/env python3
"""
Crear usuario admin para pruebas
"""

from app import create_app, db
from src.models.usuarios import Usuario

app = create_app("development")

with app.app_context():
    # Crear usuario admin
    usuario_existente = Usuario.query.filter_by(username="admin").first()

    if usuario_existente:
        print("✓ Usuario admin ya existe")
    else:
        print("Creando usuario admin...")

        usuario = Usuario(
            username="admin",
            email="admin@almacen.local",
            nombre="Administrador",
            apellido="Sistema",
            rol="Administrador",
            activo=True,
        )

        # Establecer contraseña
        usuario.set_password("admin")

        try:
            db.session.add(usuario)
            db.session.commit()
            print("✓ Usuario admin creado exitosamente")
        except Exception as e:
            print(f"✗ Error creando usuario: {e}")
            db.session.rollback()
