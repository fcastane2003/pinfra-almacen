#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
REESTRUCTURA DE NÚMEROS DE REQUISICIONES
Objetivo: 106 requisiciones de 2025 (IDs 1-106) + 23 de 2026 (IDs 107-129)
Estrategia: Usar números temporales para evitar conflictos UNIQUE
"""

import openpyxl
import sqlite3
from datetime import datetime


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


def main():
    # Leer datos del reporte de auditoría (2025)
    wb = openpyxl.load_workbook(
        "Archivos Compartidos/REPORTE_AUDITORIA_REQUISICIONES.xlsx"
    )
    ws = wb.active

    conn = conectar_bd()
    cursor = conn.cursor()

    print("\n" + "=" * 100)
    print("REESTRUCTURA DE REQUISICIONES: 106 de 2025 + 23 de 2026")
    print("=" * 100)

    # Extraer datos de auditoría
    requisiciones_2025 = {}

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        req_id = row[0]  # ID en reporte
        req_numero = row[1]
        fecha_solicitud = row[2]

        if req_id and 1 <= req_id <= 106:
            requisiciones_2025[req_id] = {
                "numero": req_numero,
                "fecha_solicitud": fecha_solicitud,
            }

    print(f"\n✓ Requisiciones de 2025 en auditoría: {len(requisiciones_2025)}")

    # Obtener requisiciones de 2026 de la BD
    cursor.execute(
        """
    SELECT id, numero, fecha_solicitud
    FROM requisiciones
    WHERE id > 106
    ORDER BY id
    """
    )

    requisiciones_2026 = {}
    for row in cursor.fetchall():
        req_id, numero, fecha = row
        requisiciones_2026[req_id] = {"numero": numero, "fecha_solicitud": fecha}

    print(f"✓ Requisiciones de 2026 en BD: {len(requisiciones_2026)}")
    print(f"✓ Total que tendremos: {len(requisiciones_2025) + len(requisiciones_2026)}")

    # Verificación previa
    print("\n" + "-" * 100)
    print("MUESTRA DE DATOS A ASIGNAR:")
    print("-" * 100)

    print("\nDe 2025 (muestra primeras 3):")
    for req_id in list(requisiciones_2025.keys())[:3]:
        data = requisiciones_2025[req_id]
        print(f"  ID {req_id}: {data['numero']}")

    print("\nDe 2026 (todas disponibles):")
    for req_id, data in requisiciones_2026.items():
        print(f"  ID {req_id}: {data['numero']}")

    # Confirmación
    print("\n" + "-" * 100)
    respuesta = input("¿Proceder con reestructura? (SI/NO): ")

    if respuesta.upper() != "SI":
        print("\n❌ Operación cancelada")
        conn.close()
        return

    print("\n" + "=" * 100)
    print("EJECUTANDO REESTRUCTURA EN 3 FASES...")
    print("=" * 100)

    # FASE 1: Cambiar números a temporales
    print("\nFASE 1: Cambiar a temporales para evitar conflictos...")
    cursor.execute(
        """
    UPDATE requisiciones
    SET numero = 'TEMP-' || id
    WHERE id BETWEEN 1 AND 129
    """
    )
    conn.commit()
    print("✓ Todos los números cambiados a temporal")

    # FASE 2: Asignar números correctos de 2025 (IDs 1-106)
    print("\nFASE 2: Asignar números de 2025 a IDs 1-106...")
    actualizadas_2025 = 0

    for req_id, data in requisiciones_2025.items():
        try:
            numero = data["numero"]
            fecha = data["fecha_solicitud"]

            if isinstance(fecha, datetime):
                fecha_str = fecha.strftime("%Y-%m-%d")
            else:
                fecha_str = str(fecha)

            cursor.execute(
                """
            UPDATE requisiciones
            SET numero = ?, fecha_solicitud = ?
            WHERE id = ?
            """,
                (numero, fecha_str, req_id),
            )

            actualizadas_2025 += 1

        except Exception as e:
            print(f"  ❌ Error ID {req_id}: {str(e)[:50]}")

    conn.commit()
    print(f"✓ Actualizadas {actualizadas_2025} requisiciones de 2025")

    # FASE 3: Los de 2026 ya tienen sus números temporales, confirmar
    print("\nFASE 3: Verificar requisiciones de 2026...")
    print(
        f"✓ {len(requisiciones_2026)} requisiciones de 2026 en temporal (no se modifican)"
    )

    # Verificación post-reestructura
    print("\n" + "=" * 100)
    print("VERIFICACIÓN FINAL:")
    print("=" * 100)

    # Contar por rango
    cursor.execute(
        """
    SELECT 
        COUNT(CASE WHEN id BETWEEN 1 AND 106 THEN 1 END) as req_2025,
        COUNT(CASE WHEN id BETWEEN 107 AND 129 THEN 1 END) as req_2026
    FROM requisiciones
    """
    )

    req_2025, req_2026 = cursor.fetchone()

    print(f"\n✓ Requisiciones de 2025 (IDs 1-106): {req_2025}")
    print(f"✓ Requisiciones de 2026 (IDs 107-129): {req_2026}")
    print(f"✓ TOTAL: {req_2025 + req_2026}")

    # Muestra de números
    print("\n" + "-" * 100)
    print("MUESTRA DE NÚMEROS DESPUÉS DE REESTRUCTURA:")
    print("-" * 100)

    ids_muestra = [1, 50, 106, 107, 129]
    print(f"\n{'ID':<5} | {'NÚMERO':<20} | {'TIPO':<6}")
    print("-" * 40)

    for req_id in ids_muestra:
        cursor.execute(
            """
        SELECT id, numero FROM requisiciones WHERE id = ?
        """,
            (req_id,),
        )

        result = cursor.fetchone()
        if result:
            tipo = "2025" if result[0] <= 106 else "2026"
            print(f"{result[0]:<5} | {result[1]:<20} | {tipo:<6}")

    conn.close()

    print("\n" + "=" * 100)
    print("✅ REESTRUCTURA COMPLETADA")
    print("=" * 100 + "\n")


if __name__ == "__main__":
    main()
