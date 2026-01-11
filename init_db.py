#!/usr/bin/env python
"""
Script para inicializar la base de datos de forma limpia
Crea todo desde cero sin errores de migración
"""

import os
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))


def init_database():
    """Inicializar base de datos desde cero"""

    db_path = Path("instance/almacen_pinfra.db")

    # Verificar y eliminar BD antigua si existe
    if db_path.exists():
        print(f"[!] Base de datos encontrada en {db_path}")
        try:
            db_path.unlink()
            print("[✓] Base de datos antigua eliminada")
        except Exception as e:
            print(f"[!] No se pudo eliminar la BD antigua: {e}")
            print("[!] Intentando sobrescribirla...")

    # Importar después de eliminar la BD
    from app import create_app
    from src.models import db
    from database.init_data import init_db_data

    try:
        print("[*] Creando aplicación Flask...")
        app = create_app()

        with app.app_context():
            print("[*] Creando tablas de base de datos...")
            db.create_all()
            print("[✓] Tablas creadas exitosamente")

            print("[*] Inicializando datos del sistema...")
            init_db_data(app)
            print("[✓] Datos iniciales cargados")

        print("\n" + "=" * 80)
        print("✅ BASE DE DATOS INICIALIZADA CORRECTAMENTE")
        print("=" * 80)
        print("\n📝 CREDENCIALES PARA LOGIN:")
        print("   Usuario: admin")
        print("   Contraseña: admin123")
        print("\n¡Sistema listo para usar!\n")

        return True

    except Exception as e:
        print(f"\n❌ ERROR al inicializar la base de datos:")
        print(f"   {str(e)}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
