#!/usr/bin/env python3
"""
INICIALIZADOR DE BASE DE DATOS
Crea la base de datos y carga datos de ejemplo
"""

import sys
import os

# Agregar la ruta del proyecto
sys.path.insert(0, os.path.dirname(__file__))


def init_database():
    """Inicializar base de datos"""
    print("\n🔧 INICIALIZANDO BASE DE DATOS...")
    print("=" * 60)

    try:
        from app import create_app, db
        from src.models.usuario import Usuario
        from src.models.producto import Producto
        from src.models.requisicion import Requisicion
        from src.models.orden_compra import OrdenCompra
        from src.models.ubicacion import Ubicacion
        from src.models.proveedor import Proveedor

        # Crear aplicación
        app = create_app()

        with app.app_context():
            # Crear todas las tablas
            db.create_all()
            print("✅ Tablas creadas")

            # Cargar datos de ejemplo
            from scripts.load_fifo_data import load_fifo_data

            load_fifo_data(app)
            print("✅ Datos cargados")

        return True

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)
