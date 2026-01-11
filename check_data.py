#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verifica los datos cargados en la base de datos"""

from app import app, db
from src.models import Usuario, Producto, Proveedor, Rol, Area, Turno

with app.app_context():
    print("\n===== RESUMEN DE DATOS CARGADOS =====\n")

    try:
        # Usuarios
        num_usuarios = db.session.query(Usuario).count()
        print(f"[*] USUARIOS: {num_usuarios}")

        # Productos
        num_productos = db.session.query(Producto).count()
        print(f"[*] PRODUCTOS: {num_productos}")

        # Proveedores
        num_proveedores = db.session.query(Proveedor).count()
        print(f"[*] PROVEEDORES: {num_proveedores}")

        # Otros
        num_roles = db.session.query(Rol).count()
        num_areas = db.session.query(Area).count()
        num_turnos = db.session.query(Turno).count()

        print(f"[*] ROLES: {num_roles}")
        print(f"[*] AREAS: {num_areas}")
        print(f"[*] TURNOS: {num_turnos}")

        # Resumen
        total = (
            num_usuarios
            + num_productos
            + num_proveedores
            + num_roles
            + num_areas
            + num_turnos
        )
        print(f"\n[OK] Total de entidades: {total}")
        print("[OK] BD lista para usar!")

    except Exception as e:
        print(f"[ERROR] {e}")
