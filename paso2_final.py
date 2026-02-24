#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PASO 2 (REVISADO): Reestructura completa de IDs 52-106
Estrategia: Usar temporales únicos para cada ID antes de asignar los correctos
"""

import openpyxl
import sqlite3
from datetime import datetime


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


def main():
    wb = openpyxl.load_workbook(
        "Archivos Compartidos/REPORTE_AUDITORIA_REQUISICIONES.xlsx"
    )
    ws = wb.active

    conn = conectar_bd()
    cursor = conn.cursor()

    print("\n" + "=" * 100)
    print("PASO 2 (REVISADO): REESTRUCTURA COMPLETA IDs 52-106")
    print("=" * 100)

    # Extraer datos del reporte para IDs 52-106
    requisiciones_52_106 = {}

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        req_id = row[0]
        req_numero = row[1]
        fecha_solicitud = row[2]

        if 52 <= req_id <= 106:
            requisiciones_52_106[req_id] = {
                "numero": req_numero,
                "fecha_solicitud": fecha_solicitud,
                "id_reporte": req_id,
            }

    print(f"\n✓ Requisiciones del reporte (IDs 52-106): {len(requisiciones_52_106)}")

    # Separar en dos grupos
    # Grupo A: IDs 52-80 del REPORTE (las 29 capturadas)
    grupo_a = {k: v for k, v in requisiciones_52_106.items() if 52 <= k <= 80}

    # Grupo B: IDs 81-106 del REPORTE (las 26 restantes)
    grupo_b = {k: v for k, v in requisiciones_52_106.items() if 81 <= k <= 106}

    print(f"  - Grupo A (IDs 52-80 reporte = 29 capturadas): {len(grupo_a)}")
    print(f"  - Grupo B (IDs 81-106 reporte = 26 restantes): {len(grupo_b)}")

    # Ordenar Grupo A por fecha
    grupo_a_ordenado = sorted(
        grupo_a.items(),
        key=lambda x: (
            x[1]["fecha_solicitud"]
            if isinstance(x[1]["fecha_solicitud"], datetime)
            else datetime.fromisoformat(str(x[1]["fecha_solicitud"]))
        ),
    )

    # Confirmación
    print("\n" + "-" * 100)
    print("PLAN:")
    print("-" * 100)
    print("1. Cambiar IDs 52-106 a temporales UNIQUE")
    print("2. Asignar Grupo A (29 capturadas) ordenado por fecha → IDs 52-80")
    print("3. Asignar Grupo B (26 restantes) → IDs 81-106")
    print("4. Mantener IDs 107-129 sin cambios")

    respuesta = input("\n¿Proceder? (SI/NO): ")

    if respuesta.upper() != "SI":
        print("\n❌ Cancelado")
        conn.close()
        return

    print("\n" + "=" * 100)
    print("EJECUTANDO REESTRUCTURA...")
    print("=" * 100)

    # FASE 1: Cambiar a temporales UNIQUE
    print("\nFASE 1: Asignar temporales únicos...")
    cursor.execute(
        """
    UPDATE requisiciones
    SET numero = 'TEMP-' || id || '-' || datetime('now')
    WHERE id BETWEEN 52 AND 106
    """
    )
    conn.commit()
    print("✓ Temporales asignados")

    # FASE 2: Asignar Grupo A ordenado
    print("\nFASE 2: Asignar Grupo A (29 capturadas) ordenado por fecha → IDs 52-80...")

    for nuevo_idx, (orig_id_reporte, data) in enumerate(grupo_a_ordenado):
        nuevo_id = 52 + nuevo_idx
        numero = data["numero"]
        fecha = data["fecha_solicitud"]

        if isinstance(fecha, datetime):
            fecha_str = fecha.strftime("%Y-%m-%d")
        else:
            fecha_str = str(fecha).split()[0]

        cursor.execute(
            """
        UPDATE requisiciones
        SET numero = ?, fecha_solicitud = ?
        WHERE id = ?
        """,
            (numero, fecha_str, nuevo_id),
        )

    conn.commit()
    print(f"✓ Actualizadas 29 requisiciones (52-80)")

    # FASE 3: Asignar Grupo B
    print("\nFASE 3: Asignar Grupo B (26 restantes) → IDs 81-106...")

    for nuevo_idx, (orig_id_reporte, data) in enumerate(grupo_b.items()):
        nuevo_id = 81 + nuevo_idx
        numero = data["numero"]
        fecha = data["fecha_solicitud"]

        if isinstance(fecha, datetime):
            fecha_str = fecha.strftime("%Y-%m-%d")
        else:
            fecha_str = str(fecha).split()[0]

        cursor.execute(
            """
        UPDATE requisiciones
        SET numero = ?, fecha_solicitud = ?
        WHERE id = ?
        """,
            (numero, fecha_str, nuevo_id),
        )

    conn.commit()
    print(f"✓ Actualizadas 26 requisiciones (81-106)")

    # Verificación
    print("\n" + "=" * 100)
    print("VERIFICACIÓN FINAL:")
    print("=" * 100)

    cursor.execute(
        """
    SELECT 
        COUNT(CASE WHEN id BETWEEN 1 AND 51 THEN 1 END) as g1,
        COUNT(CASE WHEN id BETWEEN 52 AND 80 THEN 1 END) as g2,
        COUNT(CASE WHEN id BETWEEN 81 AND 106 THEN 1 END) as g3,
        COUNT(CASE WHEN id BETWEEN 107 AND 129 THEN 1 END) as g4
    FROM requisiciones
    """
    )

    g1, g2, g3, g4 = cursor.fetchone()

    print(f"\n✓ TOTAL: {g1+g2+g3+g4}")
    print(f"  - IDs 1-51 (correctas): {g1}")
    print(f"  - IDs 52-80 (capturadas ordenadas): {g2}")
    print(f"  - IDs 81-106 (resto 2025): {g3}")
    print(f"  - IDs 107-129 (2026): {g4}")

    print("\n" + "-" * 100)
    print("MUESTRA:")
    print("-" * 100)

    ids_muestra = [1, 51, 52, 66, 80, 81, 106, 107, 129]
    print(f"\n{'ID':<5} | {'NÚMERO':<20} | {'AÑO':<6}")
    print("-" * 40)

    for req_id in ids_muestra:
        cursor.execute("SELECT id, numero FROM requisiciones WHERE id = ?", (req_id,))
        result = cursor.fetchone()
        if result:
            anno = "2025" if result[0] <= 106 else "2026"
            print(f"{result[0]:<5} | {result[1]:<20} | {anno:<6}")

    conn.close()

    print("\n" + "=" * 100)
    print("✅ PASO 2 COMPLETADO - BD REESTRUCTURADA")
    print("=" * 100 + "\n")


if __name__ == "__main__":
    main()
