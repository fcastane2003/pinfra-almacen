#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, ".")

from app import create_app, db
from src.models.usuarios import Usuario, Rol

app = create_app()

with app.app_context():
    print("\n" + "=" * 50)
    print("DIAGNOSTICO DEL USUARIO ADMIN")
    print("=" * 50)

    admin = Usuario.query.filter_by(username="admin").first()
    if admin:
        print("\n[OK] Usuario admin encontrado")
        print(f"  ID: {admin.id}")
        print(f"  Nombre: {admin.nombre}")
        print(f"  Username: {admin.username}")
        print(f"  Rol ID: {admin.rol_id}")

        if admin.rol:
            print(f"  Rol Nombre: {admin.rol.nombre}")
            print(f"  Rol Codigo: {admin.rol.codigo}")
        else:
            print(f"  [ERROR] Rol: SIN ASIGNAR (rol_id={admin.rol_id})")

        # Ver los roles disponibles
        print(f"\nRoles disponibles en la base de datos:")
        roles = Rol.query.all()
        if roles:
            for rol in roles:
                print(f"  - ID {rol.id}: {rol.nombre} (codigo: {rol.codigo})")
        else:
            print("  [ERROR] No hay roles en la base de datos")

        # Diagnosticar el problema
        print(f"\n{'='*50}")
        print("DIAGNOSTICO:")
        print("=" * 50)
        if admin.rol_id is None:
            print("[ERROR] El admin no tiene rol_id asignado")
            print("SOLUCION: Asignar un rol al admin")
        else:
            print(
                f"[ERROR] El admin tiene rol_id={admin.rol_id} pero no existe ese rol"
            )
            print("SOLUCION: Crear el rol o asignar un rol existente")
    else:
        print("[ERROR] Usuario admin NO encontrado en la base de datos")
