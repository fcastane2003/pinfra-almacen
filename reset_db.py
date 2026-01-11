#!/usr/bin/env python
"""
Script para resetear completamente la base de datos
y prepararla para el nuevo modelo con encriptación
"""

import os
import sys
import sqlite3
from pathlib import Path


def reset_database():
    """Resetear la base de datos completamente"""

    db_path = Path("instance/almacen_pinfra.db")

    print("=" * 80)
    print("RESET DE BASE DE DATOS - ALMACÉN PINFRA")
    print("=" * 80)
    print()

    # Paso 1: Eliminar BD antigua
    print("[1/5] Eliminando base de datos antigua...")
    if db_path.exists():
        try:
            # Cerrar cualquier conexión
            os.fsync(0)
            import gc

            gc.collect()

            db_path.unlink()
            print(f"     ✓ BD eliminada: {db_path}")
        except Exception as e:
            print(f"     ⚠ No se pudo eliminar: {e}")
            print("     [*] Continuando con sobrescritura...")
    else:
        print(f"     ✓ No existía BD anterior")

    # Paso 2: Crear directorio instance si no existe
    print("\n[2/5] Verificando directorio de BD...")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"     ✓ Directorio listo: {db_path.parent}")

    # Paso 3: Importar Flask y modelos
    print("\n[3/5] Importando módulos de aplicación...")
    try:
        sys.path.insert(0, str(Path(__file__).parent))
        from app import create_app
        from src.models import db

        print("     ✓ Módulos importados")
    except Exception as e:
        print(f"     ✗ Error importando módulos: {e}")
        return False

    # Paso 4: Crear aplicación y tablas
    print("\n[4/5] Creando estructura de BD...")
    try:
        app = create_app()

        with app.app_context():
            # Crear todas las tablas desde cero
            db.create_all()
            print("     ✓ Tablas creadas exitosamente")

    except Exception as e:
        print(f"     ✗ Error creando tablas: {e}")
        import traceback

        traceback.print_exc()
        return False

    # Paso 5: Inicializar datos
    print("\n[5/5] Inicializando datos del sistema...")
    try:
        with app.app_context():
            from database.init_data import init_db_data

            init_db_data(app)
            print("     ✓ Datos iniciales cargados")
    except Exception as e:
        print(f"     ✗ Error inicializando datos: {e}")
        import traceback

        traceback.print_exc()
        return False

    # Éxito
    print("\n" + "=" * 80)
    print("✅ BASE DE DATOS INICIALIZADA CORRECTAMENTE")
    print("=" * 80)
    print()
    print("📋 INFORMACIÓN DE ACCESO:")
    print("   URL del Sistema:  http://localhost:5000")
    print("   Usuario:          admin")
    print("   Contraseña:       admin123")
    print()
    print("Para iniciar la aplicación:")
    print("   python app.py")
    print()

    return True


if __name__ == "__main__":
    success = reset_database()
    sys.exit(0 if success else 1)
