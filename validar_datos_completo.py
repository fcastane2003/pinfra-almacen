#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
VALIDACION COMPLETA: Datos en BD Actual vs Backup
"""
import sqlite3
import os

print("=" * 90)
print("VALIDACION COMPLETA: COMPARACION BD ACTUAL vs BACKUP DE PRODUCCION")
print("=" * 90)

DB_ACTUAL = "almacen_pinfra.db"
DB_BACKUP = r"backups\almacen_pinfra_COMPLETO_20260108_085029.db"


def get_db_stats(db_path, label):
    """Obtener estadísticas de una BD"""
    print(f"\n{'='*90}")
    print(f"📊 ANALIZANDO: {label}")
    print(f"   Archivo: {db_path}")
    print(f"   Existe: {os.path.exists(db_path)}")
    print(f"{'='*90}")

    if not os.path.exists(db_path):
        print(f"❌ ERROR: {db_path} no existe!")
        return None

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        stats = {}

        # PRODUCTOS
        cursor.execute("SELECT COUNT(*) FROM productos")
        prod_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM productos WHERE stock_actual > 0")
        prod_activos = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(stock_actual * costo_unitario) FROM productos")
        valor_inventario = cursor.fetchone()[0]
        stats["productos"] = {
            "total": prod_count,
            "activos": prod_activos,
            "valor": valor_inventario,
        }

        # USUARIOS
        cursor.execute("SELECT COUNT(*) FROM usuarios")
        usuarios_total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol_id IS NOT NULL")
        usuarios_con_rol = cursor.fetchone()[0]
        stats["usuarios"] = {"total": usuarios_total, "con_rol": usuarios_con_rol}

        # REQUISICIONES
        cursor.execute("SELECT COUNT(*) FROM requisiciones")
        req_total = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(cantidad_solicitada) FROM requisiciones_detalle")
        req_unidades = cursor.fetchone()[0]
        stats["requisiciones"] = {"total": req_total, "unidades": req_unidades}

        # ORDENES DE COMPRA
        cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
        oc_total = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(total) FROM ordenes_compra")
        oc_valor = cursor.fetchone()[0]
        stats["ordenes_compra"] = {"total": oc_total, "valor": oc_valor}

        # FACTURAS
        cursor.execute("SELECT COUNT(*) FROM facturas")
        fact_total = cursor.fetchone()[0]
        cursor.execute("SELECT SUM(total) FROM facturas")
        fact_valor = cursor.fetchone()[0]
        stats["facturas"] = {"total": fact_total, "valor": fact_valor}

        # CATEGORIAS
        cursor.execute("SELECT COUNT(*) FROM categorias_productos")
        cat_total = cursor.fetchone()[0]
        stats["categorias"] = {"total": cat_total}

        # MARCAS
        cursor.execute("SELECT COUNT(*) FROM marcas")
        marca_total = cursor.fetchone()[0]
        stats["marcas"] = {"total": marca_total}

        # PROVEEDORES
        cursor.execute("SELECT COUNT(*) FROM proveedores")
        prov_total = cursor.fetchone()[0]
        stats["proveedores"] = {"total": prov_total}

        # MOVIMIENTOS
        cursor.execute("SELECT COUNT(*) FROM movimientos_inventario")
        mov_total = cursor.fetchone()[0]
        stats["movimientos"] = {"total": mov_total}

        conn.close()
        return stats

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
        return None


def print_comparison(actual, backup):
    """Comparar dos BD y mostrar diferencias"""
    print("\n" + "=" * 90)
    print("COMPARACION DETALLADA")
    print("=" * 90)

    if not actual or not backup:
        print("❌ No se pudo comparar - falta información")
        return

    # PRODUCTOS
    print("\n📦 PRODUCTOS:")
    print(
        f"  BD Actual:  {actual['productos']['total']:3} total | {actual['productos']['activos']:3} activos | ${actual['productos']['valor']:>12,.2f} valor"
        if actual["productos"]["valor"]
        else "  BD Actual:  N/A"
    )
    print(
        f"  Backup:     {backup['productos']['total']:3} total | {backup['productos']['activos']:3} activos | ${backup['productos']['valor']:>12,.2f} valor"
        if backup["productos"]["valor"]
        else "  Backup:     N/A"
    )
    if actual["productos"]["total"] == backup["productos"]["total"]:
        print("  ✅ COINCIDEN")
    else:
        print(
            f"  ⚠️  DIFERENCIA: {abs(actual['productos']['total'] - backup['productos']['total'])} productos"
        )

    # USUARIOS
    print("\n👥 USUARIOS:")
    print(
        f"  BD Actual:  {actual['usuarios']['total']:3} total | {actual['usuarios']['con_rol']:3} con rol"
    )
    print(
        f"  Backup:     {backup['usuarios']['total']:3} total | {backup['usuarios']['con_rol']:3} con rol"
    )
    if actual["usuarios"]["total"] == backup["usuarios"]["total"]:
        print("  ✅ COINCIDEN")
    else:
        print(
            f"  ⚠️  DIFERENCIA: {abs(actual['usuarios']['total'] - backup['usuarios']['total'])} usuarios"
        )

    # REQUISICIONES
    print("\n📋 REQUISICIONES:")
    print(
        f"  BD Actual:  {actual['requisiciones']['total']:3} total | {actual['requisiciones']['unidades']:.1f} unidades"
        if actual["requisiciones"]["unidades"]
        else "  BD Actual:  N/A"
    )
    print(
        f"  Backup:     {backup['requisiciones']['total']:3} total | {backup['requisiciones']['unidades']:.1f} unidades"
    )
    if actual["requisiciones"]["total"] == backup["requisiciones"]["total"]:
        print("  ✅ COINCIDEN")
    else:
        print(
            f"  ⚠️  DIFERENCIA: {abs(actual['requisiciones']['total'] - backup['requisiciones']['total'])} requisiciones"
        )

    # ORDENES DE COMPRA
    print("\n🛒 ORDENES DE COMPRA:")
    print(
        f"  BD Actual:  {actual['ordenes_compra']['total']:3} total | ${actual['ordenes_compra']['valor']:>12,.2f}"
        if actual["ordenes_compra"]["valor"]
        else "  BD Actual:  N/A"
    )
    print(
        f"  Backup:     {backup['ordenes_compra']['total']:3} total | ${backup['ordenes_compra']['valor']:>12,.2f}"
    )
    if actual["ordenes_compra"]["total"] == backup["ordenes_compra"]["total"]:
        print("  ✅ COINCIDEN")
    else:
        print(
            f"  ⚠️  DIFERENCIA: {abs(actual['ordenes_compra']['total'] - backup['ordenes_compra']['total'])} órdenes"
        )

    # FACTURAS
    print("\n📄 FACTURAS:")
    print(
        f"  BD Actual:  {actual['facturas']['total']:3} total | ${actual['facturas']['valor']:>12,.2f}"
        if actual["facturas"]["valor"]
        else "  BD Actual:  N/A"
    )
    print(
        f"  Backup:     {backup['facturas']['total']:3} total | ${backup['facturas']['valor']:>12,.2f}"
    )
    if actual["facturas"]["total"] == backup["facturas"]["total"]:
        print("  ✅ COINCIDEN")
    else:
        print(
            f"  ⚠️  DIFERENCIA: {abs(actual['facturas']['total'] - backup['facturas']['total'])} facturas"
        )

    # CATALOGO
    print("\n🏷️  CATEGORIAS | 🏭 MARCAS | 🏢 PROVEEDORES:")
    print(
        f"  BD Actual:  Cat:{actual['categorias']['total']:2} | Mar:{actual['marcas']['total']:2} | Prov:{actual['proveedores']['total']}"
    )
    print(
        f"  Backup:     Cat:{backup['categorias']['total']:2} | Mar:{backup['marcas']['total']:2} | Prov:{backup['proveedores']['total']}"
    )

    # MOVIMIENTOS
    print("\n📊 MOVIMIENTOS DE INVENTARIO:")
    print(f"  BD Actual:  {actual['movimientos']['total']} registros")
    print(f"  Backup:     {backup['movimientos']['total']} registros")


# Ejecutar validación
stats_actual = get_db_stats(DB_ACTUAL, "BD ACTUAL EN PRODUCCION")
stats_backup = get_db_stats(DB_BACKUP, "BACKUP COMPLETO")

# Comparar
print_comparison(stats_actual, stats_backup)

# Validación final
print("\n" + "=" * 90)
print("🔍 VALIDACION DE DATOS")
print("=" * 90)

if stats_actual and stats_backup:
    all_match = (
        stats_actual["productos"]["total"] == stats_backup["productos"]["total"]
        and stats_actual["usuarios"]["total"] == stats_backup["usuarios"]["total"]
        and stats_actual["requisiciones"]["total"]
        == stats_backup["requisiciones"]["total"]
        and stats_actual["ordenes_compra"]["total"]
        == stats_backup["ordenes_compra"]["total"]
        and stats_actual["facturas"]["total"] == stats_backup["facturas"]["total"]
    )

    if all_match:
        print("\n✅ EXCELENTE: Los datos en BD ACTUAL son IDENTICOS al BACKUP")
        print(
            "   El sistema está funcionando correctamente con datos reales de producción"
        )
    else:
        print("\n⚠️  ADVERTENCIA: Hay DIFERENCIAS entre BD ACTUAL y BACKUP")
        print("   Por favor revisar qué cambios se han hecho en la BD actual")
else:
    print("\n❌ ERROR: No se pudo completar la validación")

print("\n" + "=" * 90)
