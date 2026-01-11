#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
SETUP DE USUARIOS REALES - Script para cargar usuarios del sistema real
"""

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models import db, Usuario, Rol, Area
from datetime import datetime
import bcrypt

# Usuarios reales del sistema
USUARIOS_REALES = [
    {
        "nombre": "Administrator",
        "email": "admin@pinfra.com.mx",
        "username": "admin",
        "password": "PakIPf4@T1Hz",
        "rol": "Administrador",
        "area": "TI",
        "turno": "Nocturno",
        "telefono": "555-0100",
    },
    {
        "nombre": "Cesar Carpio",
        "email": "cesar.carpio@pinfra.com.mx",
        "username": "cesar.carpio",
        "password": "CCarpio123",
        "rol": "Coordinador",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0101",
    },
    {
        "nombre": "Francisco Castañeda",
        "email": "francisco.castaneda@pinfra.com.mx",
        "username": "francisco.castaneda",
        "password": "FCastaneda123",
        "rol": "Almacén",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0102",
    },
    {
        "nombre": "Belem Garibay",
        "email": "belem.garibay@pinfra.com.mx",
        "username": "belem.garibay",
        "password": "BGaribay123",
        "rol": "Supervisor de Intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0103",
    },
    {
        "nombre": "Abel Rivera",
        "email": "abel.rivera@pinfra.com.mx",
        "username": "abel.rivera",
        "password": "ARivera123",
        "rol": "Mantenimiento",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0104",
    },
    {
        "nombre": "Lorenzo Cabrera",
        "email": "lorenzo.cabrera@pinfra.com.mx",
        "username": "lorenzo.cabrera",
        "password": "LCabrera123",
        "rol": "Mantenimiento",
        "area": "Servicios Generales",
        "turno": "Vespertino",
        "telefono": "555-0105",
    },
    {
        "nombre": "Arcelia Castañeda",
        "email": "arcelia.castaneda@pinfra.com.mx",
        "username": "arcelia.castaneda",
        "password": "ACastaneda123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0106",
    },
    {
        "nombre": "Armando Hernandez",
        "email": "armando.hernandez@pinfra.com.mx",
        "username": "armando.hernandez",
        "password": "AHernandez123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0107",
    },
    {
        "nombre": "Cristina Sánchez",
        "email": "cristina.sánchez@pinfra.com.mx",
        "username": "cristina.sanchez",
        "password": "CSanchez123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0108",
    },
    {
        "nombre": "Patricia",
        "email": "patricia.patricia@pinfra.com.mx",
        "username": "patricia.patricia",
        "password": "PPatricia123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
        "telefono": "555-0109",
    },
    {
        "nombre": "Rodrigo Padilla Salazar",
        "email": "rodrigo.salazar@pinfra.com.mx",
        "username": "rodrigo.salazar",
        "password": "RSalazar123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
        "telefono": "555-0110",
    },
    {
        "nombre": "Rosa Isela",
        "email": "rosa.isela@pinfra.com.mx",
        "username": "rosa.isela",
        "password": "RIsela123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Matutino",
        "telefono": "555-0111",
    },
    {
        "nombre": "Sara Martinez",
        "email": "sara.martinez@pinfra.com.mx",
        "username": "sara.martinez",
        "password": "SMartinez123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
        "telefono": "555-0112",
    },
    {
        "nombre": "Sebastian Pérez",
        "email": "sebastian.perez@pinfra.com.mx",
        "username": "sebastian.perez",
        "password": "SPerez123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
        "telefono": "555-0113",
    },
    {
        "nombre": "Oralia Martinez Rodriguez",
        "email": "oralia.martinez@pinfra.com.mx",
        "username": "oralia.martinez",
        "password": "OMartinez123",
        "rol": "Auxiliar de Intendencia",
        "area": "Servicios Generales",
        "turno": "Vespertino",
        "telefono": "555-0114",
    },
]


def hash_password(password):
    """Hashear contraseña con bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def main():
    print("\n" + "=" * 80)
    print("CONFIGURACION DE USUARIOS REALES DEL SISTEMA")
    print("=" * 80 + "\n")

    app = create_app()

    with app.app_context():
        print("[*] Inicializando base de datos...")
        db.create_all()
        print("[OK] Base de datos lista\n")

        # Limpiar usuarios existentes
        print("[*] Limpiando usuarios previos...")
        Usuario.query.delete()
        db.session.commit()
        print("[OK] Base de datos limpiada\n")

        # Crear o actualizar rol admin
        print("[*] Verificando roles...")

        # Obtener o crear rol administrador
        rol_admin = Rol.query.filter_by(nombre="Administrador").first()
        if not rol_admin:
            rol_admin = Rol(
                codigo="ADM",
                nombre="Administrador",
                descripcion="Administrador del sistema",
                nivel_jerarquia=1,
            )
            db.session.add(rol_admin)

        # Crear otros roles
        rol_map = {}
        for rol_nombre in [
            "Coordinador",
            "Almacén",
            "Supervisor de Intendencia",
            "Mantenimiento",
            "Auxiliar de Intendencia",
        ]:
            rol = Rol.query.filter_by(nombre=rol_nombre).first()
            if not rol:
                rol = Rol(
                    codigo=rol_nombre[:3].upper(),
                    nombre=rol_nombre,
                    descripcion=f"Rol: {rol_nombre}",
                    nivel_jerarquia=2,
                )
                db.session.add(rol)
            rol_map[rol_nombre] = rol

        rol_map["Administrador"] = rol_admin
        db.session.commit()
        print("[OK] Roles configurados\n")

        # Procesar usuarios reales
        print("[*] Creando usuarios reales...\n")

        for i, datos in enumerate(USUARIOS_REALES, 1):
            rol = rol_map.get(datos["rol"], rol_admin)

            usuario = Usuario(
                codigo=f"USR{i:03d}",
                username=datos["username"],
                nombre=datos["nombre"],
                email=datos["email"],
                password_hash=hash_password(datos["password"]),
                rol_id=rol.id,
                activo=True,
                debe_cambiar_password=False,
            )

            db.session.add(usuario)
            print(f"  [{i:2}] {datos['username']:30} - {datos['nombre']}")

        db.session.commit()
        print(f"\n[OK] {len(USUARIOS_REALES)} usuarios creados exitosamente\n")

        # Verificar contraseñas
        print("[*] Validando autenticacion de usuarios...\n")

        usuarios_validar = ["admin", "patricia.patricia", "francisco.castaneda"]
        autenticados = 0

        for username in usuarios_validar:
            u = Usuario.query.filter_by(username=username).first()
            if u:
                # Obtener contraseña del diccionario
                datos_usuario = next(
                    (d for d in USUARIOS_REALES if d["username"] == username), None
                )
                if datos_usuario:
                    password = datos_usuario["password"]
                    es_valida = bcrypt.checkpw(
                        password.encode("utf-8"), u.password_hash.encode("utf-8")
                    )
                    if es_valida:
                        print(f"  [OK] {username}: Autenticacion EXITOSA")
                        autenticados += 1
                    else:
                        print(f"  [ERROR] {username}: Contraseña incorrecta")
                else:
                    print(f"  [ERROR] {username}: No encontrado en datos")
            else:
                print(f"  [ERROR] {username}: Usuario no encontrado en BD")

        print(
            f"\n[OK] {autenticados}/{len(usuarios_validar)} usuarios autenticados correctamente\n"
        )

        # Resumen
        print("=" * 80)
        print("RESUMEN DE CONFIGURACION")
        print("=" * 80)
        print(f"Total usuarios: {len(USUARIOS_REALES)}")
        print(f"Usuarios validados: {autenticados}")
        print("\n[OK] Sistema de usuarios configurado exitosamente")
        print("[OK] Puedes ingresar con cualquiera de los usuarios creados\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
