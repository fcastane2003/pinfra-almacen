#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cargar datos iniciales en la base de datos
"""
import sys
import os

# Añadir el directorio raíz al path
sys.path.insert(0, r"c:\Users\francisco.castaneda\almacen-pinfra")

from app import app
from database.init_data import init_db_data

print("=" * 70)
print("CARGANDO DATOS INICIALES DEL SISTEMA")
print("=" * 70)

try:
    init_db_data(app)
    print("\n✓ Datos iniciales cargados correctamente")
except Exception as e:
    print(f"\n✗ Error al cargar datos: {e}")
    import traceback

    traceback.print_exc()
    exit(1)

print("\n" + "=" * 70)
print("Verificando datos cargados...")
print("=" * 70)

with app.app_context():
    from src.models import Rol, Usuario, Area, Turno, Producto

    roles = Rol.query.count()
    usuarios = Usuario.query.count()
    areas = Area.query.count()
    turnos = Turno.query.count()
    productos = Producto.query.count()

    print(f"\n📊 Resumen de datos:")
    print(f"  - Roles: {roles}")
    print(f"  - Usuarios: {usuarios}")
    print(f"  - Áreas: {areas}")
    print(f"  - Turnos: {turnos}")
    print(f"  - Productos: {productos}")

    if usuarios > 0:
        admin = Usuario.query.filter_by(username="admin").first()
        if admin:
            print(f"\n✓ Usuario administrador encontrado: {admin.nombre}")
    else:
        print("\n⚠ No hay usuarios en la base de datos")

print("\n✅ Proceso completado")
