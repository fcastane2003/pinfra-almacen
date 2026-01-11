#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, ".")

from app import create_app, db
from src.models.usuarios import Usuario, Rol

app = create_app()

with app.app_context():
    print("\n" + "=" * 50)
    print("SOLUCION: ASIGNANDO ROL ADMINISTRADOR AL ADMIN")
    print("=" * 50)

    # Obtener el usuario admin
    admin = Usuario.query.filter_by(username="admin").first()

    if not admin:
        print("[ERROR] Usuario admin no encontrado")
        sys.exit(1)

    print(f"\n1. Usuario admin encontrado:")
    print(f"   ID: {admin.id}")
    print(f"   Username: {admin.username}")
    print(f"   Nombre: {admin.nombre}")
    print(f"   Rol ID actual: {admin.rol_id}")

    # Buscar o crear el rol administrador
    admin_rol = Rol.query.filter_by(codigo="administrador").first()

    if admin_rol:
        print(f"\n2. Rol administrador encontrado:")
        print(f"   ID: {admin_rol.id}")
        print(f"   Nombre: {admin_rol.nombre}")
    else:
        print(f"\n2. Rol administrador NO existe, creando...")
        admin_rol = Rol(
            codigo="administrador",
            nombre="Administrador",
            descripcion="Usuario administrador del sistema con acceso total",
            nivel_jerarquia=1,
            activo=True,
        )
        db.session.add(admin_rol)
        db.session.commit()
        print(f"   [OK] Rol creado con ID: {admin_rol.id}")

    # Asignar el rol al usuario admin
    print(f"\n3. Asignando rol administrador al usuario admin...")
    admin.rol_id = admin_rol.id
    db.session.commit()
    print(f"   [OK] Rol ID asignado: {admin.rol_id}")

    # Verificar la asignacion
    admin = Usuario.query.filter_by(username="admin").first()
    print(f"\n4. Verificacion final:")
    print(f"   Usuario: {admin.username}")
    print(f"   Rol ID: {admin.rol_id}")

    admin_rol_check = Rol.query.filter_by(id=admin.rol_id).first()
    if admin_rol_check:
        print(f"   Rol: {admin_rol_check.nombre}")

    print(f"\n[OK] SOLUCION COMPLETADA")
    print("    El usuario admin ahora tiene el rol administrador")
    print("    y debe tener acceso a todos los modulos")
