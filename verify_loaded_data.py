#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verifica los datos cargados en la base de datos"""

from app import app, db
from src.models import Usuario, Producto, Proveedor, Rol, Area, Turno

with app.app_context():
    print("===== RESUMEN DE DATOS EN BD =====\n")

    # Usuarios
    usuarios = Usuario.query.all()
    print(f"USUARIOS: {len(usuarios)}")
    for u in usuarios[:5]:
        print(f"  - {u.username}: {u.nombre}")
        print(f"  - {p.sku}: {p.nombre} (Stock: {p.stock_actual})")
    if len(productos) > 5:
        print(f"  ... y {len(productos)-5} mas")

    # Proveedores
    proveedores = Proveedor.query.all()
    print(f"\nPROVEEDORES: {len(proveedores)}")
    for prov in proveedores:
        print(f"  - {prov.codigo}: {prov.nombre} ({prov.contacto})")

    # Otros
    print(f"\nROLES: {len(Rol.query.all())}")
    print(f"AREAS: {len(Area.query.all())}")
    print(f"TURNOS: {len(Turno.query.all())}")

    print("\n[OK] Verificacion completada")
