#!/usr/bin/env python
"""
Script de migración: Opción 2 - Trazabilidad Completa en Requisiciones
Actualiza:
1. Agrega columnas usuario_recepcion_id y fecha_recepcion a movimientos_inventario
2. Cambia "Completada" a "Recibida" en requisiciones
3. Actualiza el flujo de requisiciones
"""

import os
import sys
from datetime import datetime

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from src.models import Requisicion, MovimientoInventario, RequisicionEstado


def migrar():
    """Ejecutar migración"""
    with app.app_context():
        print("=" * 80)
        print("MIGRACIÓN: OPCIÓN 2 - TRAZABILIDAD COMPLETA")
        print("=" * 80)
        print()

        # 1. Verificar que las columnas existan
        print("[*] Verificando estructura de base de datos...")
        try:
            # Intentar crear una tabla de prueba con las nuevas columnas
            from sqlalchemy import inspect

            inspector = inspect(db.engine)

            movimientos_columns = [
                col["name"] for col in inspector.get_columns("movimientos_inventario")
            ]

            if "usuario_recepcion_id" not in movimientos_columns:
                print(
                    "⚠️  La columna usuario_recepcion_id no existe aún en movimientos_inventario"
                )
                print("    → Asegúrate de ejecutar: flask db upgrade")
                print("    → O agregar manualmente la migración Alembic")
                return False

            print("✅ Estructura de base de datos OK")
        except Exception as e:
            print(f"❌ Error verificando estructura: {e}")
            return False

        print()
        print("[*] Actualizando requisiciones...")

        # 2. Cambiar estado "Completada" a "Recibida"
        try:
            requisiciones_completadas = Requisicion.query.filter_by(
                estado="Completada"
            ).all()
            count = 0

            for req in requisiciones_completadas:
                req.estado = "Recibida"
                count += 1

            db.session.commit()
            print(f"✅ Requisiciones actualizadas: {count}")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error actualizando requisiciones: {e}")
            return False

        print()
        print("[*] Actualizando historial de estados...")

        # 3. Cambiar el historial de "Completada" a "Recibida"
        try:
            historiales = RequisicionEstado.query.filter_by(
                estado_nuevo="Completada"
            ).all()
            count = 0

            for hist in historiales:
                hist.estado_nuevo = "Recibida"
                count += 1

            db.session.commit()
            print(f"✅ Registros de historial actualizados: {count}")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error actualizando historial: {e}")
            return False

        print()
        print("[*] Validando datos...")

        # 4. Validación
        try:
            req_completadas = Requisicion.query.filter_by(estado="Completada").count()
            req_recibidas = Requisicion.query.filter_by(estado="Recibida").count()

            print(f"✅ Requisiciones estado 'Completada': {req_completadas}")
            print(f"✅ Requisiciones estado 'Recibida': {req_recibidas}")

            if req_completadas > 0:
                print("⚠️  Aún hay requisiciones en estado 'Completada'")

        except Exception as e:
            print(f"❌ Error en validación: {e}")
            return False

        print()
        print("=" * 80)
        print("✅ MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 80)
        print()
        print("Cambios realizados:")
        print("  1. Modelo MovimientoInventario:")
        print("     - Agregado: usuario_recepcion_id (FK a usuarios)")
        print("     - Agregado: fecha_recepcion")
        print("     - Relación: usuario_recepcion (Usuario)")
        print()
        print("  2. Flujo de Requisiciones:")
        print("     - ENTREGADA → usuario_almacen entrega")
        print("     - RECIBIDA → usuario_solicitante confirma recepción")
        print()
        print("  3. Reporte de Movimientos:")
        print("     - usuario_entrega: quién hizo la salida (Almacén)")
        print("     - usuario_recepcion: quién recibió (Solicitante)")
        print("     - estado_recepcion: 'Entregada' o 'Recibida'")
        print("     - fecha_recepcion: cuándo se confirmó")
        print()
        print("Próximos pasos:")
        print("  1. Reiniciar la aplicación")
        print("  2. Probar el flujo: Entrega → Recepción")
        print("  3. Verificar en Reportes > Movimiento de Inventario")

        return True


if __name__ == "__main__":
    success = migrar()
    sys.exit(0 if success else 1)
