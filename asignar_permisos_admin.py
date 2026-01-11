#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para asignar permisos de módulos al rol administrador
"""

import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import create_app
from src.models.usuarios import Rol
from src.models import db
from sqlalchemy import text

app = create_app()


def asignar_permisos_admin():
    """Asignar todos los permisos al rol administrador"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("ASIGNACIÓN DE PERMISOS AL ROL ADMINISTRADOR")
        print("=" * 80 + "\n")

        # Buscar rol admin
        rol = Rol.query.filter_by(codigo="admin").first()

        if not rol:
            print("[ERROR] Rol 'admin' no encontrado")
            return False

        print(f"[*] Rol encontrado: {rol.nombre}")
        print(f"[*] Asignando permisos a módulos...")

        # Módulos disponibles
        modulos = [
            "inventario",
            "requisiciones",
            "compras",
            "reportes",
            "usuarios",
            "configuracion",
            "alertas",
            "tableros",
            "permisos",
            "proveedores",
            "modulos",
            "sistema",
        ]

        # Usar SQL directo para insertar permisos
        try:
            # Primero, eliminar permisos existentes del rol admin
            db.session.execute(
                text("DELETE FROM rol_privilegios WHERE rol_id = :rol_id"),
                {"rol_id": rol.id},
            )

            # Insertar permisos para todos los módulos
            for modulo in modulos:
                db.session.execute(
                    text(
                        """
                        INSERT INTO rol_privilegios (rol_id, nombre_modulo, permitido, creado_en, actualizado_en)
                        VALUES (:rol_id, :modulo, 1, datetime('now'), datetime('now'))
                    """
                    ),
                    {"rol_id": rol.id, "modulo": modulo},
                )
                print(f"  [✓] Permiso asignado: {modulo}")

            db.session.commit()

            print(f"\n[OK] Permisos asignados correctamente")
            print(f"[OK] Total de módulos: {len(modulos)}")

            return True

        except Exception as e:
            print(f"[ERROR] {str(e)}")
            db.session.rollback()
            return False


if __name__ == "__main__":
    try:
        if asignar_permisos_admin():
            print("\n[OK] ASIGNACIÓN DE PERMISOS EXITOSA\n")
            sys.exit(0)
        else:
            print("\n[ERROR] FALLO AL ASIGNAR PERMISOS\n")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {str(e)}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)
