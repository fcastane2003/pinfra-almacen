#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PASO 2: Reestructurar requisiciones 52-80
Extraer las 29 requisiciones capturadas, ordenar por fecha, asignar IDs correctos
"""

import openpyxl
import sqlite3
from datetime import datetime


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


def main():
    # Leer reporte de auditoría
    wb = openpyxl.load_workbook(
        "Archivos Compartidos/REPORTE_AUDITORIA_REQUISICIONES.xlsx"
    )
    ws = wb.active

    conn = conectar_bd()
    cursor = conn.cursor()

    print("\n" + "=" * 100)
    print("PASO 2: INTEGRAR 29 REQUISICIONES CAPTURADAS (IDs 52-80)")
    print("=" * 100)

    # Estrategia: Extraer requisiciones 52-80 del reporte de auditoría
    # Estas son las "29 capturadas" que deben reordenarse por fecha

    requisiciones_a_integrar = {}

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        req_id = row[0]  # ID en reporte (52-80)
        req_numero = row[1]
        fecha_solicitud = row[2]

        # Requisiciones capturadas: IDs 52-80 del reporte
        if 52 <= req_id <= 80:
            if req_id not in requisiciones_a_integrar:
                requisiciones_a_integrar[req_id] = {
                    "numero": req_numero,
                    "fecha_solicitud": fecha_solicitud,
                    "id_reporte": req_id,
                }

    print(f"\n✓ Requisiciones capturadas a integrar: {len(requisiciones_a_integrar)}")

    # Ordenar por fecha para intercalar correctamente
    requisiciones_ordenadas = sorted(
        requisiciones_a_integrar.items(),
        key=lambda x: (
            x[1]["fecha_solicitud"]
            if isinstance(x[1]["fecha_solicitud"], datetime)
            else datetime.fromisoformat(str(x[1]["fecha_solicitud"]))
        ),
    )

    print(f"\n✓ Ordenadas por fecha (primeras 3 y últimas 3):")
    print("-" * 100)

    for idx, (orig_id, data) in enumerate(
        requisiciones_ordenadas[:3] + requisiciones_ordenadas[-3:]
    ):
        fecha = data["fecha_solicitud"]
        if isinstance(fecha, datetime):
            fecha_str = fecha.strftime("%Y-%m-%d")
        else:
            fecha_str = str(fecha).split()[0]

        nuevo_id = (
            52 + idx if idx < 3 else 52 + len(requisiciones_ordenadas) - (3 - idx)
        )
        print(f"  ID reporte {orig_id} → ID {nuevo_id}: {data['numero']} ({fecha_str})")

    # Crear mapeo: ID original del reporte → ID nuevo en BD
    mapeo_ids = {}
    for nuevo_idx, (orig_id, data) in enumerate(requisiciones_ordenadas):
        nuevo_id = 52 + nuevo_idx
        mapeo_ids[orig_id] = nuevo_id

    # Confirmación
    print("\n" + "-" * 100)
    respuesta = input("¿Proceder con integración? (SI/NO): ")

    if respuesta.upper() != "SI":
        print("\n❌ Operación cancelada")
        conn.close()
        return

    print("\n" + "=" * 100)
    print("EJECUTANDO INTEGRACIÓN...")
    print("=" * 100)

    # Necesitamos reorganizar la BD:
    # 1. IDs 1-51: Mantener como están
    # 2. IDs 52-80: Asignar requisiciones capturadas ordenadas por fecha
    # 3. IDs 81-106: Mantener requisiciones del reporte (IDs 81-106 del reporte)
    # 4. IDs 107-129: Mantener requisiciones de 2026

    print("\nFASE 1: Obtener datos de requisiciones 81-106 (que irán a IDs 81-106)...")

    requisiciones_81_106 = {}
    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        req_id = row[0]
        req_numero = row[1]
        fecha_solicitud = row[2]

        if 81 <= req_id <= 106:
            requisiciones_81_106[req_id] = {
                "numero": req_numero,
                "fecha_solicitud": fecha_solicitud,
            }

    print(f"✓ Requisiciones 81-106: {len(requisiciones_81_106)}")

    # Ahora actualizar la BD
    print(
        "\nFASE 2: Actualizar requisiciones 52-80 con datos capturados (ordenados por fecha)..."
    )

    actualizadas = 0
    for nuevo_idx, (orig_id, data) in enumerate(requisiciones_ordenadas):
        nuevo_id = 52 + nuevo_idx
        numero = data["numero"]
        fecha = data["fecha_solicitud"]

        if isinstance(fecha, datetime):
            fecha_str = fecha.strftime("%Y-%m-%d")
        else:
            fecha_str = str(fecha).split()[0]

        try:
            cursor.execute(
                """
            UPDATE requisiciones
            SET numero = ?, fecha_solicitud = ?
            WHERE id = ?
            """,
                (numero, fecha_str, nuevo_id),
            )

            actualizadas += 1

        except Exception as e:
            print(f"  ❌ Error ID {nuevo_id}: {str(e)[:50]}")

    conn.commit()
    print(f"✓ Actualizadas {actualizadas} requisiciones (52-80)")

    print("\nFASE 3: Actualizar requisiciones 81-106...")

    actualizadas_81_106 = 0
    for orig_id, data in requisiciones_81_106.items():
        numero = data["numero"]
        fecha = data["fecha_solicitud"]

        if isinstance(fecha, datetime):
            fecha_str = fecha.strftime("%Y-%m-%d")
        else:
            fecha_str = str(fecha).split()[0]

        try:
            cursor.execute(
                """
            UPDATE requisiciones
            SET numero = ?, fecha_solicitud = ?
            WHERE id = ?
            """,
                (numero, fecha_str, orig_id),
            )

            actualizadas_81_106 += 1

        except Exception as e:
            print(f"  ❌ Error ID {orig_id}: {str(e)[:50]}")

    conn.commit()
    print(f"✓ Actualizadas {actualizadas_81_106} requisiciones (81-106)")

    # Verificación
    print("\n" + "=" * 100)
    print("VERIFICACIÓN FINAL:")
    print("=" * 100)

    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    total = cursor.fetchone()[0]

    cursor.execute(
        """
    SELECT 
        COUNT(CASE WHEN id BETWEEN 1 AND 51 THEN 1 END) as grupo_1,
        COUNT(CASE WHEN id BETWEEN 52 AND 80 THEN 1 END) as grupo_2,
        COUNT(CASE WHEN id BETWEEN 81 AND 106 THEN 1 END) as grupo_3,
        COUNT(CASE WHEN id BETWEEN 107 AND 129 THEN 1 END) as grupo_4
    FROM requisiciones
    """
    )

    g1, g2, g3, g4 = cursor.fetchone()

    print(f"\n✓ Total requisiciones: {total}")
    print(f"  - IDs 1-51 (correctas): {g1}")
    print(f"  - IDs 52-80 (capturadas ordenadas): {g2}")
    print(f"  - IDs 81-106 (resto 2025): {g3}")
    print(f"  - IDs 107-129 (2026): {g4}")

    # Muestra de números
    print("\n" + "-" * 100)
    print("MUESTRA DE NÚMEROS FINALES:")
    print("-" * 100)

    ids_muestra = [1, 51, 52, 65, 80, 106, 107, 129]
    print(f"\n{'ID':<5} | {'NÚMERO':<20} | {'AÑO':<6}")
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
            anno = "2025" if result[0] <= 106 else "2026"
            print(f"{result[0]:<5} | {result[1]:<20} | {anno:<6}")

    conn.close()

    print("\n" + "=" * 100)
    print("✅ PASO 2 COMPLETADO")
    print("=" * 100 + "\n")


if __name__ == "__main__":
    main()
