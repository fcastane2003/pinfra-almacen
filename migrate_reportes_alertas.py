#!/usr/bin/env python3
"""
Script de migración para crear las nuevas tablas de reportes y alertas
Ejecutar: python migrate_reportes_alertas.py
"""

from app import app, db
from src.models.reportes import (
    ReporteValuacionInventario,
    HistorialConsumoLote,
    AlertaInventario,
    ConfiguracionAlerta,
)


def migrate():
    """Ejecuta la migración para crear las nuevas tablas"""
    with app.app_context():
        print("[*] Iniciando migración de reportes y alertas...")

        try:
            # Crear todas las tablas
            db.create_all()

            print("[✓] Tabla 'reportes_valuacion_inventario' creada")
            print("[✓] Tabla 'historial_consumo_lotes' creada")
            print("[✓] Tabla 'alertas_inventario' creada")
            print("[✓] Tabla 'configuracion_alertas' creada")

            print("\n[OK] Migración completada exitosamente!")
            print("\nTablas disponibles en la base de datos:")
            print("  - reportes_valuacion_inventario")
            print("  - historial_consumo_lotes")
            print("  - alertas_inventario")
            print("  - configuracion_alertas")

            return True

        except Exception as e:
            print(f"\n[ERROR] Error durante la migración: {e}")
            db.session.rollback()
            return False


if __name__ == "__main__":
    success = migrate()
    exit(0 if success else 1)
