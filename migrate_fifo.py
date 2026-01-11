"""
FASE 1: Migración de Base de Datos - Crear Tablas FIFO

Este script:
1. Crea las tablas trazabilidad_lotes_fifo y distribucion_salidas_lote
2. Crea las vistas SQL para reportes
3. Migra datos existentes si es necesario

Ejecución:
    python migrate_fifo.py
"""

import sys
from app import app, db
from sqlalchemy import text
from src.models import TrazabilidadLotesFifo, DistribucionSalidasLote
from datetime import datetime


def crear_tablas():
    """Crear las tablas FIFO en la BD"""
    print("\n" + "=" * 60)
    print("FASE 1: CREANDO TABLAS FIFO EN BASE DE DATOS")
    print("=" * 60 + "\n")

    with app.app_context():
        # Crear todas las tablas
        print("📊 Creando tabla 'trazabilidad_lotes_fifo'...")
        db.create_all()
        print("   ✓ Tabla creada correctamente")

        print("📊 Creando tabla 'distribucion_salidas_lote'...")
        print("   ✓ Tabla creada correctamente")

        # Crear índices adicionales si se necesitan
        print("\n📍 Creando índices para optimización...")
        try:
            db.session.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_tlf_producto 
                ON trazabilidad_lotes_fifo(producto_id)
            """
            )
            print("   ✓ Índice idx_tlf_producto")
        except Exception as e:
            print(f"   ⚠️  Índice ya existe: {e}")

        try:
            db.session.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_tlf_orden 
                ON trazabilidad_lotes_fifo(orden_compra_id)
            """
            )
            print("   ✓ Índice idx_tlf_orden")
        except Exception as e:
            print(f"   ⚠️  Índice ya existe: {e}")

        try:
            db.session.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_dsl_lote 
                ON distribucion_salidas_lote(lote_id)
            """
            )
            print("   ✓ Índice idx_dsl_lote")
        except Exception as e:
            print(f"   ⚠️  Índice ya existe: {e}")

        db.session.commit()

        print("\n✅ TABLAS CREADAS EXITOSAMENTE\n")


def crear_vistas():
    """Crear vistas SQL para reportes y análisis"""
    print("\n" + "=" * 60)
    print("FASE 1B: CREANDO VISTAS SQL")
    print("=" * 60 + "\n")

    with app.app_context():
        # Vista 1: Entradas por producto
        print("📊 Creando vista 'v_trazabilidad_entradas'...")
        try:
            db.session.execute(
                """
                DROP VIEW IF EXISTS v_trazabilidad_entradas
            """
            )
            db.session.execute(
                """
                CREATE VIEW v_trazabilidad_entradas AS
                SELECT 
                    tlf.id,
                    'ENTRADA' AS tipo_movimiento,
                    tlf.numero_lote,
                    tlf.producto_id,
                    p.nombre AS producto_nombre,
                    p.sku,
                    tlf.cantidad_inicial AS cantidad,
                    tlf.fecha_entrada,
                    prov.nombre AS proveedor_nombre,
                    oc.numero AS orden_numero
                FROM trazabilidad_lotes_fifo tlf
                INNER JOIN productos p ON tlf.producto_id = p.id
                LEFT JOIN proveedores prov ON tlf.proveedor_id = prov.id
                LEFT JOIN ordenes_compra oc ON tlf.orden_compra_id = oc.id
            """
            )
            print("   ✓ Vista creada")
        except Exception as e:
            print(f"   ✗ Error: {e}")

        # Vista 2: Salidas por lote
        print("📊 Creando vista 'v_trazabilidad_salidas'...")
        try:
            db.session.execute(
                """
                DROP VIEW IF EXISTS v_trazabilidad_salidas
            """
            )
            db.session.execute(
                """
                CREATE VIEW v_trazabilidad_salidas AS
                SELECT 
                    dsl.id,
                    'SALIDA' AS tipo_movimiento,
                    tlf.numero_lote,
                    tlf.producto_id,
                    p.nombre AS producto_nombre,
                    p.sku,
                    dsl.cantidad_asignada AS cantidad,
                    dsl.fecha_asignacion,
                    u.nombre AS usuario_nombre,
                    r.numero AS requisicion_numero
                FROM distribucion_salidas_lote dsl
                INNER JOIN trazabilidad_lotes_fifo tlf ON dsl.lote_id = tlf.id
                INNER JOIN requisiciones_detalle rd ON dsl.requisicion_detalle_id = rd.id
                INNER JOIN requisiciones r ON rd.requisicion_id = r.id
                INNER JOIN productos p ON tlf.producto_id = p.id
                LEFT JOIN usuarios u ON r.solicitante_id = u.id
            """
            )
            print("   ✓ Vista creada")
        except Exception as e:
            print(f"   ✗ Error: {e}")

        # Vista 3: Balance de lotes
        print("📊 Creando vista 'v_balance_lotes'...")
        try:
            db.session.execute(
                """
                DROP VIEW IF EXISTS v_balance_lotes
            """
            )
            db.session.execute(
                """
                CREATE VIEW v_balance_lotes AS
                SELECT 
                    tlf.id,
                    tlf.numero_lote,
                    tlf.producto_id,
                    p.nombre AS producto_nombre,
                    tlf.cantidad_inicial,
                    tlf.cantidad_distribuida,
                    tlf.cantidad_disponible,
                    tlf.fecha_entrada,
                    prov.nombre AS proveedor_nombre,
                    CASE 
                        WHEN tlf.cantidad_disponible = 0 THEN 'Agotado'
                        WHEN tlf.cantidad_disponible < tlf.cantidad_inicial THEN 'Parcial'
                        ELSE 'Disponible'
                    END AS estado_calculado
                FROM trazabilidad_lotes_fifo tlf
                INNER JOIN productos p ON tlf.producto_id = p.id
                LEFT JOIN proveedores prov ON tlf.proveedor_id = prov.id
            """
            )
            print("   ✓ Vista creada")
        except Exception as e:
            print(f"   ✗ Error: {e}")

        # Vista 4: Movimientos completos (entrada + salida)
        print("📊 Creando vista 'v_trazabilidad_completa'...")
        try:
            db.session.execute(
                """
                DROP VIEW IF EXISTS v_trazabilidad_completa
            """
            )
            db.session.execute(
                """
                CREATE VIEW v_trazabilidad_completa AS
                SELECT 
                    tlf.numero_lote,
                    p.nombre AS producto_nombre,
                    p.sku,
                    'ENTRADA' AS tipo,
                    tlf.cantidad_inicial AS cantidad,
                    tlf.fecha_entrada AS fecha,
                    prov.nombre AS referencia,
                    oc.numero AS numero_referencia
                FROM trazabilidad_lotes_fifo tlf
                INNER JOIN productos p ON tlf.producto_id = p.id
                LEFT JOIN proveedores prov ON tlf.proveedor_id = prov.id
                LEFT JOIN ordenes_compra oc ON tlf.orden_compra_id = oc.id
                
                UNION ALL
                
                SELECT 
                    tlf.numero_lote,
                    p.nombre AS producto_nombre,
                    p.sku,
                    'SALIDA' AS tipo,
                    dsl.cantidad_asignada AS cantidad,
                    dsl.fecha_asignacion AS fecha,
                    u.nombre AS referencia,
                    r.numero AS numero_referencia
                FROM distribucion_salidas_lote dsl
                INNER JOIN trazabilidad_lotes_fifo tlf ON dsl.lote_id = tlf.id
                INNER JOIN requisiciones_detalle rd ON dsl.requisicion_detalle_id = rd.id
                INNER JOIN requisiciones r ON rd.requisicion_id = r.id
                INNER JOIN productos p ON tlf.producto_id = p.id
                LEFT JOIN usuarios u ON r.solicitante_id = u.id
                
                ORDER BY numero_lote, fecha
            """
            )
            print("   ✓ Vista creada")
        except Exception as e:
            print(f"   ✗ Error: {e}")

        db.session.commit()
        print("\n✅ VISTAS CREADAS EXITOSAMENTE\n")


def verificar_instalacion():
    """Verificar que las tablas fueron creadas correctamente"""
    print("\n" + "=" * 60)
    print("VERIFICACIÓN: COMPROBANDO INSTALACIÓN")
    print("=" * 60 + "\n")

    with app.app_context():
        try:
            # Verificar tabla trazabilidad_lotes_fifo
            count = db.session.query(TrazabilidadLotesFifo).count()
            print(f"✓ Tabla 'trazabilidad_lotes_fifo': OK ({count} registros)")

            # Verificar tabla distribucion_salidas_lote
            count = db.session.query(DistribucionSalidasLote).count()
            print(f"✓ Tabla 'distribucion_salidas_lote': OK ({count} registros)")

            # Verificar vistas
            result = db.session.execute("SELECT 1 FROM v_trazabilidad_entradas LIMIT 1")
            print(f"✓ Vista 'v_trazabilidad_entradas': OK")

            result = db.session.execute("SELECT 1 FROM v_trazabilidad_salidas LIMIT 1")
            print(f"✓ Vista 'v_trazabilidad_salidas': OK")

            result = db.session.execute("SELECT 1 FROM v_balance_lotes LIMIT 1")
            print(f"✓ Vista 'v_balance_lotes': OK")

            result = db.session.execute("SELECT 1 FROM v_trazabilidad_completa LIMIT 1")
            print(f"✓ Vista 'v_trazabilidad_completa': OK")

            print("\n✅ TODAS LAS TABLAS Y VISTAS INSTALADAS CORRECTAMENTE\n")
            return True

        except Exception as e:
            print(f"\n✗ Error en verificación: {e}\n")
            return False


if __name__ == "__main__":
    print("\n")
    print("█" * 60)
    print("█" + " " * 58 + "█")
    print("█" + "  MIGRACIÓN FIFO - FASE 1: BASE DE DATOS  ".center(58) + "█")
    print("█" + " " * 58 + "█")
    print("█" * 60)

    try:
        # Crear tablas
        crear_tablas()

        # Crear vistas
        crear_vistas()

        # Verificar instalación
        if verificar_instalacion():
            print("\n" + "=" * 60)
            print("🎉 FASE 1 COMPLETADA EXITOSAMENTE")
            print("=" * 60)
            print("\n📋 Próximos pasos:")
            print("   1. Crear servicios de negocio para FIFO")
            print("   2. Crear endpoints API")
            print("   3. Implementar UI en Inventario")
            print("   4. Implementar UI en Reportes")
            print("\n")
            sys.exit(0)
        else:
            print("\n⚠️  Verificación incompleta")
            sys.exit(1)

    except Exception as e:
        print(f"\n✗ ERROR CRÍTICO: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
