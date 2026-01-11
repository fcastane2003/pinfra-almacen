#!/usr/bin/env python3
"""
Extraer datos reales del 2025 desde los respaldos de base de datos
"""

import sqlite3
import json
from pathlib import Path
import logging

# Silenciar logs de SQL
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)

# Rutas de respaldo
RESPALDO_COMPLETO = r"backups\almacen_pinfra_COMPLETO_20260108_085029.db"
RESPALDO_2025 = r"backups\almacen_pinfra_RESPALDO_2026-01-07.db"


def examinar_respaldo(path_respaldo):
    """Examinar un respaldo y extraer datos"""
    if not Path(path_respaldo).exists():
        print(f"❌ No existe: {path_respaldo}")
        return None

    try:
        conn = sqlite3.connect(path_respaldo)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        print(f"\n{'='*70}")
        print(f"  📋 ANALIZANDO: {Path(path_respaldo).name}")
        print(f"{'='*70}")

        # Obtener tabla
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        tablas = [row[0] for row in cursor.fetchall()]
        print(f"\n📊 TABLAS DISPONIBLES ({len(tablas)}):")
        for tabla in tablas:
            print(f"   - {tabla}")

        # Contar datos críticos
        datos = {}

        # Productos
        try:
            cursor.execute("SELECT COUNT(*) FROM productos")
            productos = cursor.fetchone()[0]
            datos["productos"] = productos
            print(f"\n📦 PRODUCTOS: {productos}")
            if productos > 0:
                cursor.execute(
                    "SELECT id, nombre, sku, stock_actual, costo_unitario FROM productos LIMIT 3"
                )
                for row in cursor.fetchall():
                    print(
                        f"   - {row['nombre']} (SKU: {row['sku']}, Stock: {row['stock_actual']}, Costo: ${row['costo_unitario']})"
                    )
        except:
            print(f"⚠️  No se pudo leer productos")

        # Proveedores
        try:
            cursor.execute("SELECT COUNT(*) FROM proveedores")
            proveedores = cursor.fetchone()[0]
            datos["proveedores"] = proveedores
            print(f"\n🏢 PROVEEDORES: {proveedores}")
            if proveedores > 0:
                cursor.execute(
                    "SELECT id, nombre, contacto, email FROM proveedores LIMIT 3"
                )
                for row in cursor.fetchall():
                    print(f"   - {row['nombre']} ({row['contacto']})")
        except:
            print(f"⚠️  No se pudo leer proveedores")

        # Órdenes de compra
        try:
            cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
            ocs = cursor.fetchone()[0]
            datos["ordenes_compra"] = ocs
            print(f"\n📋 ÓRDENES DE COMPRA: {ocs}")
            if ocs > 0:
                cursor.execute(
                    """
                    SELECT oc.numero, oc.estado, oc.fecha_creacion, oc.total,
                           p.nombre as proveedor_nombre
                    FROM ordenes_compra oc
                    LEFT JOIN proveedores p ON oc.proveedor_id = p.id
                    LIMIT 5
                """
                )
                for row in cursor.fetchall():
                    print(
                        f"   - {row['numero']}: {row['proveedor_nombre']} ({row['estado']}) - ${row['total']}"
                    )
        except Exception as e:
            print(f"⚠️  No se pudo leer OC: {e}")

        # Requisiciones
        try:
            cursor.execute("SELECT COUNT(*) FROM requisiciones")
            requisiciones = cursor.fetchone()[0]
            datos["requisiciones"] = requisiciones
            print(f"\n📝 REQUISICIONES: {requisiciones}")
            if requisiciones > 0:
                cursor.execute(
                    """
                    SELECT numero, estado, fecha_solicitud FROM requisiciones LIMIT 5
                """
                )
                for row in cursor.fetchall():
                    print(
                        f"   - {row['numero']}: {row['estado']} ({row['fecha_solicitud']})"
                    )
        except:
            print(f"⚠️  No se pudo leer requisiciones")

        # Facturas
        try:
            cursor.execute("SELECT COUNT(*) FROM facturas")
            facturas = cursor.fetchone()[0]
            datos["facturas"] = facturas
            print(f"\n🧾 FACTURAS: {facturas}")
        except:
            print(f"⚠️  No se pudo leer facturas")

        # Lotes (FIFO)
        try:
            cursor.execute("SELECT COUNT(*) FROM lotes")
            lotes = cursor.fetchone()[0]
            datos["lotes"] = lotes
            print(f"\n🔢 LOTES (FIFO): {lotes}")
            if lotes > 0:
                cursor.execute(
                    """
                    SELECT id, numero_lote, cantidad_actual FROM lotes LIMIT 3
                """
                )
                for row in cursor.fetchall():
                    print(
                        f"   - {row['numero_lote']}: {row['cantidad_actual']} unidades"
                    )
        except:
            print(f"⚠️  No se pudo leer lotes")

        # Verificar si existe OC-INICIAL
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM ordenes_compra WHERE numero LIKE '%inicial%' OR numero LIKE '%INICIAL%'"
            )
            oc_inicial = cursor.fetchone()[0]
            print(
                f"\n🎯 OC-INICIAL/FAC-INICIAL: {'✅ EXISTE' if oc_inicial > 0 else '❌ NO EXISTE'}"
            )
            if oc_inicial > 0:
                cursor.execute(
                    """
                    SELECT numero, estado, fecha_creacion FROM ordenes_compra 
                    WHERE numero LIKE '%inicial%' OR numero LIKE '%INICIAL%'
                """
                )
                for row in cursor.fetchall():
                    print(f"   - {row['numero']} ({row['estado']})")
        except:
            print(f"⚠️  No se pudo verificar OC-INICIAL")

        conn.close()
        return datos

    except Exception as e:
        print(f"❌ Error al examinar {path_respaldo}: {e}")
        return None


def main():
    print("\n" + "=" * 70)
    print("  🔍 REVISOR DE RESPALDOS DE BASE DE DATOS")
    print("  Buscando datos reales del 2025")
    print("=" * 70)

    # Examinar respaldo completo (más reciente)
    datos1 = examinar_respaldo(RESPALDO_COMPLETO)

    # Examinar respaldo 2025
    datos2 = examinar_respaldo(RESPALDO_2025)

    print("\n" + "=" * 70)
    print("  📊 RESUMEN COMPARATIVO")
    print("=" * 70)

    if datos1 and datos2:
        print(f"\nRESPALDO COMPLETO (8 ene):")
        for k, v in datos1.items():
            print(f"   {k}: {v}")

        print(f"\nRESPALDO 2025 (7 ene):")
        for k, v in datos2.items():
            print(f"   {k}: {v}")

        print(f"\n🎯 RECOMENDACIÓN:")
        if datos1.get("productos", 0) > 0 and datos1.get("ordenes_compra", 0) > 0:
            print(f"   ✅ Usar RESPALDO COMPLETO (tiene más datos)")
        elif datos2.get("productos", 0) > 0 and datos2.get("ordenes_compra", 0) > 0:
            print(f"   ✅ Usar RESPALDO 2025 (datos más completos)")
        else:
            print(f"   ⚠️  Ambos respaldos tienen datos limitados")

    print("\n" + "=" * 70 + "\n")


if __name__ == "__main__":
    main()
