#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script directo para asignar permisos de módulos al rol administrador
Usa sqlite3 directamente sin la aplicación Flask
"""

import sqlite3
import sys
import io
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB_PATH = "instance/almacen_pinfra.db"


def asignar_permisos_admin():
    """Asignar todos los permisos al rol administrador usando SQL directo"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        print("\n" + "=" * 80)
        print("ASIGNACIÓN DE PERMISOS AL ROL ADMINISTRADOR (DIRECTO)")
        print("=" * 80 + "\n")

        # Verificar que el rol admin existe
        cursor.execute("SELECT id, nombre FROM roles WHERE codigo = ?", ("admin",))
        rol = cursor.fetchone()

        if not rol:
            print("[ERROR] Rol 'admin' no encontrado")
            conn.close()
            return False

        rol_id, rol_nombre = rol
        print(f"[*] Rol encontrado: {rol_nombre} (ID: {rol_id})")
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

        # Obtener timestamp actual
        ahora = datetime.now().isoformat()

        # Primero, eliminar permisos existentes del rol admin
        print(f"\n[*] Eliminando permisos anteriores...")
        cursor.execute("DELETE FROM rol_privilegios WHERE rol_id = ?", (rol_id,))
        print(f"    -> {cursor.rowcount} permisos eliminados")

        # Insertar permisos para todos los módulos
        print(f"\n[*] Insertando nuevos permisos...")
        for modulo in modulos:
            cursor.execute(
                """
                INSERT INTO rol_privilegios (rol_id, nombre_modulo, permitido, creado_en, actualizado_en)
                VALUES (?, ?, 1, ?, ?)
            """,
                (rol_id, modulo, ahora, ahora),
            )
            print(f"  [✓] Permiso asignado: {modulo}")

        conn.commit()

        print(f"\n[OK] Permisos asignados correctamente")
        print(f"[OK] Total de módulos: {len(modulos)}")

        # Verificar que se insertaron correctamente
        cursor.execute(
            "SELECT COUNT(*) FROM rol_privilegios WHERE rol_id = ? AND permitido = 1",
            (rol_id,),
        )
        count = cursor.fetchone()[0]
        print(f"[OK] Verificación: {count} permisos activos en la BD")

        conn.close()
        return True

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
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
