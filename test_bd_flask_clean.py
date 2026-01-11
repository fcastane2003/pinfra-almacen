#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

sys.path.insert(0, r"c:\Users\francisco.castaneda\almacen-pinfra")

print("=" * 80)
print("VERIFICACION DIRECTA - ACCESO A BD DESDE FLASK APP")
print("=" * 80)

try:
    from app import app, db

    with app.app_context():
        from src.models.usuarios import Usuario

        usuarios = Usuario.query.all()

        print(f"\nTotal usuarios en BD: {len(usuarios)}")

        usuario_ids = {
            "arcelia.castaneda": None,
            "cristina.sanchez": None,
            "sebastian.perez": None,
            "oralia.martinez": None,
        }

        for user in usuarios:
            if user.username in usuario_ids:
                usuario_ids[user.username] = user

        print(f"\nBuscando los 4 usuarios:")
        encontrados = 0
        for username, usuario in usuario_ids.items():
            if usuario:
                print(
                    f"  OK - {username:30} | {usuario.nombre:30} | Area: {usuario.area_id}, Turno: {usuario.turno_id}"
                )
                encontrados += 1
            else:
                print(f"  NO - {username:30} | NO ENCONTRADO")

        print(f"\nRESULTADO: {encontrados}/4 usuarios encontrados")

        if encontrados == 4:
            print("\n[SUCCESS] BD ESTA CORRECTA - Flask tiene acceso a los datos")
            print("          Los cambios estan PERSISTIDOS en la BD")
        else:
            print(f"\n[WARNING] Solo {encontrados} usuarios de 4")

except Exception as e:
    print(f"[ERROR] {e}")
    import traceback

    traceback.print_exc()

print("=" * 80)
