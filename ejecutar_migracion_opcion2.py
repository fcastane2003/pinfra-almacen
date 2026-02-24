#!/usr/bin/env python
"""
Script de Ejecución de Migración: Opción 2 - Trazabilidad Completa
Ejecuta las alteraciones de BD de forma segura
"""

import os
import sys
import sqlite3
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def ejecutar_migracion():
    """Ejecutar migración de base de datos"""

    print("=" * 80)
    print("EJECUTAR MIGRACIÓN: OPCIÓN 2 - TRAZABILIDAD COMPLETA")
    print("=" * 80)
    print()

    # Ubicación de la BD
    db_path = "database/almacen_pinfra.db"

    if not os.path.exists(db_path):
        print(f"❌ ERROR: Base de datos no encontrada en {db_path}")
        return False

    print(f"✅ Base de datos encontrada: {db_path}")
    print()

    try:
        # Conectar a BD
        print("[*] Conectando a la base de datos...")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print("✅ Conexión exitosa")
        print()

        # 1. Verificar tabla existe
        print("[*] Verificando estructura actual...")
        cursor.execute("PRAGMA table_info(movimientos_inventario)")
        columns = {row[1] for row in cursor.fetchall()}

        print(f"   Columnas existentes: {len(columns)}")
        print(
            f"   - usuario_recepcion_id: {'✅ EXISTE' if 'usuario_recepcion_id' in columns else '❌ NO EXISTE'}"
        )
        print(
            f"   - fecha_recepcion: {'✅ EXISTE' if 'fecha_recepcion' in columns else '❌ NO EXISTE'}"
        )
        print()

        # 2. Agregar columnas
        print("[*] Agregando nuevas columnas...")

        if "usuario_recepcion_id" not in columns:
            cursor.execute(
                "ALTER TABLE movimientos_inventario ADD COLUMN usuario_recepcion_id INTEGER"
            )
            print("   ✅ usuario_recepcion_id agregado")
        else:
            print("   ℹ️  usuario_recepcion_id ya existe")

        if "fecha_recepcion" not in columns:
            cursor.execute(
                "ALTER TABLE movimientos_inventario ADD COLUMN fecha_recepcion DATETIME"
            )
            print("   ✅ fecha_recepcion agregado")
        else:
            print("   ℹ️  fecha_recepcion ya existe")

        print()

        # 3. Actualizar estados
        print("[*] Actualizando estados de requisiciones...")

        # Contar antes
        cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'Completada'")
        antes_completada = cursor.fetchone()[0]

        # Actualizar
        cursor.execute(
            "UPDATE requisiciones SET estado = 'Recibida' WHERE estado = 'Completada'"
        )
        actualizadas = cursor.rowcount

        print(f"   ✅ Requisiciones actualizadas: {actualizadas}")
        print()

        # 4. Actualizar historial
        print("[*] Actualizando historial de estados...")

        cursor.execute(
            "UPDATE requisiciones_estados SET estado_nuevo = 'Recibida' WHERE estado_nuevo = 'Completada'"
        )
        hist_actualizados = cursor.rowcount

        print(f"   ✅ Registros de historial actualizados: {hist_actualizados}")
        print()

        # 5. Crear índices
        print("[*] Creando índices para mejor performance...")

        try:
            cursor.execute(
                "CREATE INDEX idx_movimientos_usuario_recepcion ON movimientos_inventario(usuario_recepcion_id)"
            )
            print("   ✅ Índice idx_movimientos_usuario_recepcion creado")
        except sqlite3.OperationalError as e:
            if "already exists" in str(e):
                print("   ℹ️  Índice idx_movimientos_usuario_recepcion ya existe")
            else:
                raise

        try:
            cursor.execute(
                "CREATE INDEX idx_movimientos_fecha_recepcion ON movimientos_inventario(fecha_recepcion)"
            )
            print("   ✅ Índice idx_movimientos_fecha_recepcion creado")
        except sqlite3.OperationalError as e:
            if "already exists" in str(e):
                print("   ℹ️  Índice idx_movimientos_fecha_recepcion ya existe")
            else:
                raise

        print()

        # 6. Validaciones
        print("[*] Validando cambios...")

        cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'Recibida'")
        recibidas = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'Completada'")
        completadas = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM movimientos_inventario")
        total_movimientos = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM movimientos_inventario WHERE usuario_recepcion_id IS NOT NULL"
        )
        movimientos_con_recepcion = cursor.fetchone()[0]

        print(f"   ✅ Requisiciones en estado 'Recibida': {recibidas}")
        print(f"   ✅ Requisiciones en estado 'Completada': {completadas}")
        print(f"   ✅ Total de movimientos: {total_movimientos}")
        print(
            f"   ✅ Movimientos con usuario_recepcion registrado: {movimientos_con_recepcion}"
        )
        print()

        # 7. Commit
        print("[*] Guardando cambios en base de datos...")
        conn.commit()
        print("✅ Cambios guardados exitosamente")
        print()

        # Resumen
        print("=" * 80)
        print("✅ MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 80)
        print()
        print("Cambios aplicados:")
        print(f"  • Requisiciones migradas a 'Recibida': {actualizadas}")
        print(f"  • Registros de historial actualizados: {hist_actualizados}")
        print(f"  • Índices creados: 2")
        print()
        print("Próximos pasos:")
        print("  1. Reiniciar la aplicación: python app.py")
        print("  2. Probar el flujo de requisiciones")
        print("  3. Verificar reporte de movimientos de inventario")
        print()
        print(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        conn.close()
        return True

    except sqlite3.OperationalError as e:
        print(f"❌ ERROR SQL: {e}")
        return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = ejecutar_migracion()
    sys.exit(0 if success else 1)
