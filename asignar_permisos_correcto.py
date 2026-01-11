#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar y asignar permisos al rol ADMIN
"""

import sqlite3
import sys
import io
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB_PATH = "instance/almacen_pinfra.db"


def asignar_permisos_admin_correcto():
    """Asignar todos los permisos al rol administrador (ADMIN en mayúsculas)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        print("\n" + "=" * 80)
        print("ASIGNACIÓN DE PERMISOS AL ROL ADMINISTRADOR")
        print("=" * 80 + "\n")

        # Verificar estructura
        cursor.execute("PRAGMA table_info(roles_privilegios)")
        cols = cursor.fetchall()
        print("[*] Columnas en roles_privilegios:")
        for col in cols:
            print(f"    - {col[1]} ({col[2]})")

        # Verificar que el rol ADMIN existe
        cursor.execute(
            "SELECT id, nombre FROM roles WHERE codigo = ? OR codigo = ?",
            ("ADMIN", "admin"),
        )
        rol = cursor.fetchone()

        if not rol:
            print("\n[ERROR] Rol 'ADMIN' no encontrado")
            conn.close()
            return False

        rol_id, rol_nombre = rol
        print(f"\n[*] Rol encontrado: {rol_nombre} (ID: {rol_id})")

        # Verificar permisos actuales
        cursor.execute(
            "SELECT COUNT(*) FROM roles_privilegios WHERE rol_id = ?", (rol_id,)
        )
        current_count = cursor.fetchone()[0]
        print(f"[*] Permisos actuales: {current_count}")

        if current_count > 0:
            cursor.execute(
                "SELECT nombre_modulo FROM roles_privilegios WHERE rol_id = ?",
                (rol_id,),
            )
            permisos = cursor.fetchall()
            print("    Módulos asignados:")
            for perm in permisos:
                print(f"      - {perm[0]}")

        print(f"\n[*] Asignando permisos a módulos...")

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
        cursor.execute("DELETE FROM roles_privilegios WHERE rol_id = ?", (rol_id,))
        eliminados = cursor.rowcount
        print(f"    -> {eliminados} permisos eliminados")

        # Insertar permisos para todos los módulos
        print(f"\n[*] Insertando nuevos permisos...")
        for modulo in modulos:
            cursor.execute(
                """
                INSERT INTO roles_privilegios (rol_id, modulo, accion, permitido, creado_en, actualizado_en)
                VALUES (?, ?, 'leer', 1, ?, ?)
            """,
                (rol_id, modulo, ahora, ahora),
            )
            print(f"  [✓] Permiso asignado: {modulo}")

        conn.commit()

        # Verificar que se insertaron correctamente
        cursor.execute(
            "SELECT COUNT(*) FROM roles_privilegios WHERE rol_id = ? AND permitido = 1",
            (rol_id,),
        )
        count = cursor.fetchone()[0]

        print(f"\n[OK] Permisos asignados correctamente")
        print(f"[OK] Total de módulos: {len(modulos)}")
        print(f"[OK] Verificación: {count} permisos activos en la BD")

        # Listar los permisos asignados
        print(f"\n[*] Módulos permitidos para {rol_nombre}:")
        cursor.execute(
            "SELECT modulo FROM roles_privilegios WHERE rol_id = ? ORDER BY modulo",
            (rol_id,),
        )
        permisos_nuevos = cursor.fetchall()
        for perm in permisos_nuevos:
            print(f"    ✓ {perm[0]}")

        conn.close()
        return True

    except Exception as e:
        print(f"\n[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    try:
        if asignar_permisos_admin_correcto():
            print("\n" + "=" * 80)
            print("ASIGNACIÓN DE PERMISOS EXITOSA")
            print("=" * 80 + "\n")
            print("[✓] Los cambios se aplicarán después de recargar el navegador\n")
            sys.exit(0)
        else:
            print("\n[ERROR] FALLO AL ASIGNAR PERMISOS\n")
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {str(e)}\n")
        import traceback

        traceback.print_exc()
        sys.exit(1)
