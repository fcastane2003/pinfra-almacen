#!/usr/bin/env python
"""Comparar dos bases de datos de almacén"""
import sqlite3
import os

bd_actual = r"c:\Users\francisco.castaneda\almacen-pinfra\almacen_pinfra.db"
bd_nueva = r"d:\Pako\almacen-pinfra\instance\almacen_pinfra.db"

print("=" * 80)
print("COMPARACION DE BASES DE DATOS")
print("=" * 80)


def get_db_stats(db_path, label):
    if not os.path.exists(db_path):
        print(f"\n❌ ERROR: BD no existe: {db_path}")
        return None

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        print(f"\n📊 {label}")
        print(f"   Ruta: {db_path}")
        print(f"   Tamaño: {os.path.getsize(db_path) / 1024 / 1024:.2f} MB\n")

        tables = [
            "productos",
            "usuarios",
            "requisiciones",
            "ordenes_compra",
            "facturas",
            "movimientos_inventario",
        ]

        stats = {}
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                stats[table] = count
                print(f"   ✓ {table:30s}: {count:6d}")
            except Exception as e:
                stats[table] = -1
                print(f"   ✗ {table:30s}: ERROR")

        conn.close()
        return stats

    except Exception as e:
        print(f"   ❌ Error conectando: {e}")
        return None


print("\n")
stats_actual = get_db_stats(bd_actual, "BD ACTUAL (Sistema)")
stats_nueva = get_db_stats(bd_nueva, "BD NUEVA (Usuario)")

if stats_actual and stats_nueva:
    print("\n" + "=" * 80)
    print("RESUMEN COMPARATIVO")
    print("=" * 80 + "\n")

    total_actual = sum(v for v in stats_actual.values() if v >= 0)
    total_nueva = sum(v for v in stats_nueva.values() if v >= 0)

    has_difference = False
    for table in [
        "productos",
        "usuarios",
        "requisiciones",
        "ordenes_compra",
        "facturas",
    ]:
        actual = stats_actual.get(table, -1)
        nueva = stats_nueva.get(table, -1)

        if actual >= 0 and nueva >= 0:
            diff = nueva - actual
            if diff > 0:
                print(f"   📈 {table:30s}: {actual:6d} → {nueva:6d} ({diff:+6d})")
                has_difference = True
            elif diff < 0:
                print(f"   📉 {table:30s}: {actual:6d} → {nueva:6d} ({diff:+6d})")
                has_difference = True
            else:
                print(f"   ➜  {table:30s}: {actual:6d} (igual)")

    print(f"\n   📊 TOTAL REGISTROS: {total_actual} → {total_nueva}")
    print(f"\n" + "=" * 80)

    if total_nueva > total_actual:
        print(
            f"\n✅ RECOMENDACION: BD NUEVA tiene {total_nueva - total_actual} registros MÁS"
        )
        print("   → Considerar restaurar desde la BD nueva")
    elif total_nueva < total_actual:
        print(
            f"\n⚠️  RECOMENDACION: BD ACTUAL tiene {total_actual - total_nueva} registros MÁS"
        )
        print("   → Mantener BD actual")
    else:
        print(f"\n🔄 AMBAS BDs tienen el mismo número total de registros")

        if not has_difference:
            print("   → Los datos son idénticos")
        else:
            print("   → Pero hay diferencias en las tablas individuales")
