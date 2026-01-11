#!/usr/bin/env python
"""
Script para cargar datos iniciales en la base de datos
"""
import sys
import os

# Agregar el directorio actual al path
sys.path.insert(0, os.getcwd())

from app import app, db
from src.models import Usuario, Rol, Area, Turno
from datetime import datetime


def load_initial_data():
    """Carga los datos iniciales en la base de datos"""
    with app.app_context():
        try:
            # Verificar si ya existe el usuario admin
            admin_user = Usuario.query.filter_by(username="admin").first()
            if admin_user:
                print("[SKIP] Usuario 'admin' ya existe en la BD")
                return

            # Crear rol administrador si no existe
            admin_role = Rol.query.filter_by(nombre="Administrador").first()
            if not admin_role:
                admin_role = Rol(
                    codigo="ROL_ADMIN",
                    nombre="Administrador",
                    descripcion="Acceso total al sistema",
                    activo=True,
                )
                db.session.add(admin_role)
                db.session.flush()
                print(f"[OK] Rol Administrador creado")

            # Crear área predeterminada si no existe
            area = Area.query.filter_by(nombre="Administración").first()
            if not area:
                area = Area(
                    nombre="Administración",
                    descripcion="Área de administración del sistema",
                    activo=True,
                )
                db.session.add(area)
                db.session.flush()
                print(f"[OK] Área 'Administración' creada")

            # Crear turno predeterminado si no existe
            turno = Turno.query.filter_by(nombre="Diurno").first()
            if not turno:
                turno = Turno(
                    nombre="Diurno",
                    hora_inicio="08:00",
                    hora_fin="17:00",
                    activo=True,
                )
                db.session.add(turno)
                db.session.flush()
                print(f"[OK] Turno 'Diurno' creado")

            # Crear usuario admin
            admin_user = Usuario(
                codigo="ADM001",
                nombre="Administrador Sistema",
                username="admin",
                email="admin@almacen.local",
                telefono="0000000000",
                rol_id=admin_role.id,
                area_id=area.id,
                turno_id=turno.id,
                activo=True,
            )
            # Establecer contraseña 'admin'
            admin_user.set_password("admin")

            db.session.add(admin_user)
            db.session.commit()

            print(f"[OK] Usuario 'admin' creado exitosamente")
            print(f"    Username: admin")
            print(f"    Contraseña: admin")
            print(f"    Rol: Administrador")

        except Exception as e:
            db.session.rollback()
            print(f"[ERROR] Error cargando datos iniciales: {str(e)}")
            import traceback

            traceback.print_exc()
            sys.exit(1)


if __name__ == "__main__":
    print("[*] Iniciando carga de datos iniciales...")
    load_initial_data()
    print("[OK] Datos iniciales cargados correctamente")
