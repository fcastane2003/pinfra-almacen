#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simplificado para verificar y sincronizar permisos en la BD
"""

import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from app import app, db
from src.models.usuarios import Usuario, Rol, RolPrivilegio
from src.services.permission_matrix_service import MatrizPermisosService

with app.app_context():
    print("\n" + "=" * 80)
    print("SINCRONIZADOR DE PERMISOS - ALMACÉN PINFRA")
    print("=" * 80)

    # Buscar Cesar Carpio
    print("\n🔍 BUSCANDO A CESAR CARPIO...")
    cesar = Usuario.query.filter(Usuario.nombre.ilike("%Cesar%")).first()

    if cesar:
        print(f"\n✓ Usuario encontrado: {cesar.nombre}")
        print(f"  Email: {cesar.email}")
        if cesar.rol_obj:
            print(f"  Rol: {cesar.rol_obj.nombre} (ID: {cesar.rol_obj.id})")
        else:
            print(f"  ⚠️  No tiene rol asignado")
    else:
        print("\n✗ Usuario 'Cesar' no encontrado")

    # Sincronizar permisos
    print("\n" + "=" * 80)
    print("SINCRONIZANDO PERMISOS DESDE MATRIZ_PERMISOS...")
    print("=" * 80)

    contador = 0
    for rol_nombre, modulos in MatrizPermisosService.MATRIZ_PERMISOS.items():
        rol = Rol.query.filter_by(nombre=rol_nombre).first()

        if not rol:
            print(f"⚠️  Rol '{rol_nombre}' no existe")
            continue

        print(f"\n📌 {rol_nombre} (ID: {rol.id})")

        # Eliminar permisos existentes
        RolPrivilegio.query.filter_by(rol_id=rol.id).delete()

        # Agregar nuevos
        for modulo, acciones in modulos.items():
            for accion in acciones:
                permiso = RolPrivilegio(
                    rol_id=rol.id, modulo=modulo, accion=accion, permitido=True
                )
                db.session.add(permiso)
                contador += 1
                print(f"  ✓ {modulo} > {accion}")

    db.session.commit()
    print(f"\n✓ Sincronización completada: {contador} permisos")

    # Mostrar permisos de Cesar nuevamente
    if cesar and cesar.rol_obj:
        print("\n" + "=" * 80)
        print(f"PERMISOS DE {cesar.nombre} ({cesar.rol_obj.nombre})")
        print("=" * 80)

        permisos = RolPrivilegio.query.filter_by(rol_id=cesar.rol_obj.id).all()

        permisos_por_modulo = {}
        for permiso in permisos:
            if permiso.modulo not in permisos_por_modulo:
                permisos_por_modulo[permiso.modulo] = []
            permisos_por_modulo[permiso.modulo].append(permiso.accion)

        for modulo in sorted(permisos_por_modulo.keys()):
            print(f"\n📦 {modulo}")
            for accion in sorted(permisos_por_modulo[modulo]):
                print(f"   ✓ {accion}")

    print("\n" + "=" * 80 + "\n")
