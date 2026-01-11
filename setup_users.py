#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SETUP DE USUARIOS - Script para validar y configurar credenciales
"""

import sys
import os
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models import db, Usuario, Rol, Area
from datetime import datetime
import bcrypt

# Credenciales de usuarios
USUARIOS = {
    "admin": "Admin123!",
    "cesar.carpio": "CCarpio123",
    "francisco.castaneda": "FCastaneda123",
    "maria.garcia": "MGarcia123",
    "carlos.lopez": "CLopez123",
    "diana.martinez": "DMartinez123",
    "jorge.sanchez": "JSanchez123",
    "laura.fernandez": "LFernandez123",
    "miguel.torres": "MTorres123",
    "paula.romero": "PRomero123",
    "sergio.moreno": "SMoreno123",
    "valentina.castro": "VCastro123",
    "andres.vargas": "AVargas123",
    "rosa.herrera": "RHerrera123",
    "luis.montoya": "LMontoya123",
}


def hash_password(password):
    """Hashear contraseña con bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def main():
    print("\n" + "=" * 80)
    print("CONFIGURACION DE USUARIOS DEL SISTEMA")
    print("=" * 80 + "\n")

    app = create_app()

    with app.app_context():
        print("[*] Inicializando base de datos...")
        db.create_all()
        print("[OK] Base de datos lista\n")

        # Obtener rol admin (o crear si no existe)
        print("[*] Buscando rol 'admin'...")
        rol_admin = Rol.query.filter_by(nombre="admin").first()

        if not rol_admin:
            print("    [+] Creando rol 'admin'...")
            rol_admin = Rol(
                codigo="ADMIN",
                nombre="admin",
                descripcion="Administrador del sistema",
                nivel_jerarquia=1,
            )
            db.session.add(rol_admin)
            db.session.commit()
        print("[OK] Rol 'admin' disponible\n")

        # Procesar usuarios
        print("[*] Procesando usuarios...\n")

        usuarios_creados = 0
        usuarios_actualizados = 0

        for i, (username, password) in enumerate(USUARIOS.items(), 1):
            usuario = Usuario.query.filter_by(username=username).first()

            if usuario:
                print(f"  [{username}] Actualizando contraseña...")
                usuario.password_hash = hash_password(password)
                usuario.debe_cambiar_password = False
                usuario.activo = True
                db.session.add(usuario)
                usuarios_actualizados += 1
            else:
                print(f"  [{username}] Creando usuario...")

                # Generar código único: USR001, USR002, etc.
                codigo = f"USR{i:03d}"

                nuevo_usuario = Usuario(
                    codigo=codigo,
                    username=username,
                    nombre=username.replace(".", " ").title(),
                    email=f"{username}@almacen.local",
                    rol_id=rol_admin.id if username == "admin" else None,
                    activo=True,
                    debe_cambiar_password=False,
                )
                nuevo_usuario.password_hash = hash_password(password)
                db.session.add(nuevo_usuario)
                usuarios_creados += 1

        db.session.commit()
        print(f"\n[OK] {usuarios_creados} usuarios creados")
        print(f"[OK] {usuarios_actualizados} usuarios actualizados\n")

        # Listar todos los usuarios
        print("[*] Lista de usuarios del sistema:\n")
        usuarios = Usuario.query.all()

        for i, u in enumerate(usuarios, 1):
            rol_str = f"[{u.rol_obj.nombre}]" if u.rol_obj else "[sin rol]"
            activo = "ACTIVO" if u.activo else "INACTIVO"
            print(f"  {i:2}. {u.username:25} {u.nombre:30} {rol_str:12} {activo}")

        print(f"\n[OK] Total: {len(usuarios)} usuarios\n")

        # Pruebas de login
        print("[*] Probando autenticacion de usuarios...\n")

        usuarios_prueba = ["admin", "cesar.carpio", "francisco.castaneda"]
        autenticados = 0

        for username in usuarios_prueba:
            u = Usuario.query.filter_by(username=username).first()
            if u:
                # Verificar contraseña
                password = USUARIOS[username]
                try:
                    es_valida = bcrypt.checkpw(
                        password.encode("utf-8"), u.password_hash.encode("utf-8")
                    )
                    if es_valida:
                        print(f"  [OK] {username}: Autenticacion EXITOSA")
                        autenticados += 1
                    else:
                        print(f"  [ERROR] {username}: Contraseña incorrecta")
                except Exception as e:
                    print(f"  [ERROR] {username}: {str(e)}")
            else:
                print(f"  [ERROR] {username}: Usuario no encontrado")

        print(
            f"\n[OK] {autenticados}/{len(usuarios_prueba)} usuarios autenticados correctamente\n"
        )

        # Resumen final
        print("=" * 80)
        print("RESUMEN DE CONFIGURACION")
        print("=" * 80)
        print(f"Total usuarios: {len(usuarios)}")
        print(f"Usuarios creados: {usuarios_creados}")
        print(f"Usuarios actualizados: {usuarios_actualizados}")
        print(f"Usuarios autenticados: {autenticados}/{len(usuarios_prueba)}")
        print("\n[OK] Sistema de usuarios configurado exitosamente\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
