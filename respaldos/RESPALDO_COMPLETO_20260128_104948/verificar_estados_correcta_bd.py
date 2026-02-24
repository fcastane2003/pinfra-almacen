#!/usr/bin/env python3
"""
Verificar estados reales de requisiciones en la base de datos correcta
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("instance") / "almacen_pinfra.db"

print(f"Usando BD: {DB_PATH}")
print(f"Existe: {DB_PATH.exists()}")

try:
    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()

    # Verificar que la tabla existe
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%requisicion%'"
    )
    requisicion_table = cursor.fetchone()

    if not requisicion_table:
        print("\n❌ Tabla 'requisicion' NO encontrada")
        print("\nTablas disponibles:")
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
        )
        for table in cursor.fetchall():
            print(f"  - {table[0]}")
        exit(1)

    print(f"✓ Tabla encontrada: {requisicion_table[0]}")

    # Obtener columnas
    cursor.execute(f"PRAGMA table_info({requisicion_table[0]})")
    columnas = cursor.fetchall()
    print(f"\nColumnas: {[col[1] for col in columnas]}")

    # Obtener todos los estados
    cursor.execute(
        f"SELECT estado, COUNT(*) as cantidad FROM {requisicion_table[0]} GROUP BY estado ORDER BY cantidad DESC"
    )
    estados = cursor.fetchall()

    print("\n" + "=" * 80)
    print("ESTADOS REALES DE REQUISICIONES EN LA BD")
    print("=" * 80)

    if not estados:
        print("\n⚠️  No hay requisiciones en la base de datos")
    else:
        print("\nEstados encontrados:")
        for estado, cantidad in estados:
            print(f"  {estado:20} : {cantidad:3} requisiciones")

        # Contar totales
        total = sum(c for _, c in estados)
        print(f"\n  {'TOTAL':20} : {total:3} requisiciones")

        # Verificar si hay estados esperados
        print("\n" + "-" * 80)
        print("ANÁLISIS:")
        print("-" * 80)

        estados_esperados = [
            "Pendiente",
            "Validada",
            "Aprobada",
            "Entregada",
            "Recibida",
            "Rechazada",
        ]
        estados_encontrados = [e[0] for e in estados]

        print("\nEstados esperados vs encontrados:")
        for estado_esp in estados_esperados:
            if estado_esp in estados_encontrados:
                count = next(c for e, c in estados if e == estado_esp)
                print(f"  ✓ {estado_esp:20} : {count}")
            else:
                print(f"  ✗ {estado_esp:20} : 0")

        # Verificar problema
        print("\n" + "-" * 80)
        print("DIAGNÓSTICO PUNTOS 7 Y 8:")
        print("-" * 80)

        recibida_count = next((c for e, c in estados if e == "Recibida"), 0)
        entregada_count = next((c for e, c in estados if e == "Entregada"), 0)
        pendiente_count = next((c for e, c in estados if e == "Pendiente"), 0)
        validada_count = next((c for e, c in estados if e == "Validada"), 0)
        aprobada_count = next((c for e, c in estados if e == "Aprobada"), 0)

        pendientes_total = (
            pendiente_count + validada_count + aprobada_count + entregada_count
        )

        print(f"\nPUNTO 7 (Requisiciones Entregadas):")
        print(f"  Busca estado='Recibida'")
        print(f"  Encontrado: {recibida_count}")

        print(f"\nPUNTO 8 (Requisiciones Pendientes):")
        print(f"  Busca estados: 'Pendiente', 'Validada', 'Aprobada', 'Entregada'")
        print(f"  Pendiente    : {pendiente_count}")
        print(f"  Validada     : {validada_count}")
        print(f"  Aprobada     : {aprobada_count}")
        print(f"  Entregada    : {entregada_count}")
        print(f"  {'TOTAL':20} : {pendientes_total}")

        print(f"\nPUNTO 6 (Total): {total}")
        print(
            f"Punt7 + Punto8 = {recibida_count} + {pendientes_total} = {recibida_count + pendientes_total}"
        )

        if recibida_count + pendientes_total == total:
            print("✓ Suma correcta")
        else:
            print(
                f"❌ ERROR: No coinciden ({recibida_count + pendientes_total} != {total})"
            )

finally:
    conn.close()
