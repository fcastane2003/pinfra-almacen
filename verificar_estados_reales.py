#!/usr/bin/env python3
"""
Verificar estados reales de requisiciones en la base de datos
"""

import sqlite3
from collections import Counter

DB_PATH = "almacen_pinfra.db"

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Verificar que la tabla existe
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='requisicion'"
    )
    if not cursor.fetchone():
        print("❌ Tabla 'requisicion' NO encontrada")
        print("\nTablas disponibles:")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        for table in cursor.fetchall():
            print(f"  - {table[0]}")
        exit(1)

    # Obtener todos los estados
    cursor.execute(
        "SELECT estado, COUNT(*) as cantidad FROM requisicion GROUP BY estado ORDER BY cantidad DESC"
    )
    estados = cursor.fetchall()

    print("=" * 80)
    print("ESTADOS REALES DE REQUISICIONES EN LA BD")
    print("=" * 80)

    if not estados:
        print("\n⚠️  No hay requisiciones en la base de datos")
    else:
        print("\nEstados encontrados:")
        for estado, cantidad in estados:
            print(f"  {estado:15} : {cantidad:3} requisiciones")

        # Contar totales
        total = sum(c for _, c in estados)
        print(f"\n  {'TOTAL':15} : {total:3} requisiciones")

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
                print(f"  ✓ {estado_esp:15} : {count}")
            else:
                print(f"  ✗ {estado_esp:15} : 0 (NO ENCONTRADO)")

        # Verificar problema
        print("\n" + "-" * 80)
        print("PROBLEMA DETECTADO:")
        print("-" * 80)

        recibida_count = next((c for e, c in estados if e == "Recibida"), 0)
        pendientes_count = sum(
            c
            for e, c in estados
            if e in ["Pendiente", "Validada", "Aprobada", "Entregada"]
        )

        if recibida_count == 0:
            print(f"\n⚠️  NO hay requisiciones en estado 'Recibida' ({recibida_count})")
            print(f"   → Punto 7 mostrará 0 | $0.00")
        else:
            print(f"\n✓ Hay {recibida_count} requisiciones en estado 'Recibida'")

        if pendientes_count == 0:
            print(f"⚠️  NO hay requisiciones en proceso ({pendientes_count})")
            print(f"   → Punto 8 mostrará 0 | $0.00")
        else:
            print(f"✓ Hay {pendientes_count} requisiciones en proceso")

        # Sugerencia
        print("\n" + "-" * 80)
        print("SOLUCIÓN POSIBLE:")
        print("-" * 80)
        if recibida_count == 0 and pendientes_count == 0 and total > 0:
            print("\n⚠️  TODAS las requisiciones están en estados NO previstos:")
            print("\nEstados encontrados que NO se esperaban:")
            for estado, count in estados:
                if estado not in estados_esperados:
                    print(f"  - {estado} : {count} requisiciones")
            print("\n💡 Posibilidades:")
            print("  1. Los estados fueron modificados después de las requisiciones")
            print(
                "  2. Los estados tienen variaciones (mayúsculas/minúsculas/espacios)"
            )
            print("  3. El código que transiciona estados está incompleto")

finally:
    conn.close()
