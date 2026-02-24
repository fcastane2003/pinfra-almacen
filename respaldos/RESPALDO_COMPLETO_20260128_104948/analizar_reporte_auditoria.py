#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Analizar REPORTE_AUDITORIA_REQUISICIONES.xlsx
Extraer requisiciones con su fecha y número correcto
Buscar solicitantes en BD
"""

import openpyxl
import sqlite3
from datetime import datetime
from collections import OrderedDict


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


def main():
    # Leer Excel
    wb = openpyxl.load_workbook(
        "Archivos Compartidos/REPORTE_AUDITORIA_REQUISICIONES.xlsx"
    )
    ws = wb.active

    print("\n" + "=" * 120)
    print("ANÁLISIS: REPORTE_AUDITORIA_REQUISICIONES.xlsx")
    print("=" * 120)

    # Extraer requisiciones únicas del Excel
    requisiciones_excel = OrderedDict()

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        req_id = row[0]  # ID
        req_numero = row[1]  # Requisicion (ej: REQ-061025-001)
        fecha_solicitud = row[2]  # Fecha Solicitud

        if req_id and req_numero:
            if req_id not in requisiciones_excel:
                requisiciones_excel[req_id] = {
                    "numero": req_numero,
                    "fecha_solicitud": fecha_solicitud,
                    "productos": [],
                }

    print(
        f"\n✓ Total de requisiciones únicas encontradas en Excel: {len(requisiciones_excel)}"
    )

    # Conectar BD
    conn = conectar_bd()
    cursor = conn.cursor()

    print("\n" + "-" * 120)
    print("REQUISICIONES EN EXCEL vs BD:")
    print("-" * 120)
    print(
        f"{'REQ#':<5} | {'NÚMERO':<20} | {'FECHA':<12} | {'EN BD?':<8} | {'SOLICITANTE EN BD':<30}"
    )
    print("-" * 120)

    for req_id, data in requisiciones_excel.items():
        numero = data["numero"]
        fecha = data["fecha_solicitud"]

        # Buscar en BD
        cursor.execute(
            """
        SELECT r.solicitante_id, u.nombre
        FROM requisiciones r
        LEFT JOIN usuarios u ON r.solicitante_id = u.id
        WHERE r.numero = ?
        """,
            (numero,),
        )

        result = cursor.fetchone()
        en_bd = "✓ SÍ" if result else "❌ NO"
        solicitante = result[1] if result else "---"

        # Formatear fecha
        if isinstance(fecha, datetime):
            fecha_str = fecha.strftime("%Y-%m-%d")
        else:
            fecha_str = str(fecha)

        print(
            f"{req_id:<5} | {numero:<20} | {fecha_str:<12} | {en_bd:<8} | {solicitante:<30}"
        )

    # Análisis de requisiciones que NO están en BD
    print("\n" + "=" * 120)
    print("REQUISICIONES EN EXCEL QUE NO ESTÁN EN BD:")
    print("=" * 120)

    no_en_bd = []
    for req_id, data in requisiciones_excel.items():
        numero = data["numero"]
        cursor.execute("SELECT id FROM requisiciones WHERE numero = ?", (numero,))
        if not cursor.fetchone():
            no_en_bd.append((req_id, numero, data["fecha_solicitud"]))

    if no_en_bd:
        print(f"\nTotal a insertar: {len(no_en_bd)}\n")
        print(f"{'REQ#':<5} | {'NÚMERO':<20} | {'FECHA':<12}")
        print("-" * 50)
        for req_id, numero, fecha in no_en_bd:
            if isinstance(fecha, datetime):
                fecha_str = fecha.strftime("%Y-%m-%d")
            else:
                fecha_str = str(fecha)
            print(f"{req_id:<5} | {numero:<20} | {fecha_str:<12}")
    else:
        print("✓ Todas las requisiciones del Excel están en BD")

    # Requisiciones en rango 78-106
    print("\n" + "=" * 120)
    print("REQUISICIONES EN RANGO 78-106 (SEGÚN AUDITORÍA):")
    print("=" * 120)

    cursor.execute(
        """
    SELECT r.id, r.numero, r.fecha_solicitud, u.nombre, r.estado
    FROM requisiciones r
    LEFT JOIN usuarios u ON r.solicitante_id = u.id
    WHERE r.id BETWEEN 78 AND 106
    ORDER BY r.id
    """
    )

    resultados = cursor.fetchall()
    if resultados:
        print(f"\nTotal encontradas: {len(resultados)}\n")
        print(
            f"{'ID':<5} | {'NÚMERO':<20} | {'FECHA':<12} | {'SOLICITANTE':<30} | {'ESTADO':<12}"
        )
        print("-" * 90)
        for row in resultados:
            fecha_str = row[2].split()[0] if row[2] else "---"
            print(
                f"{row[0]:<5} | {row[1]:<20} | {fecha_str:<12} | {row[3] or 'SIN USUARIO':<30} | {row[4]:<12}"
            )

    # Verificación: ¿Qué fechas tienen las requisiciones 78-106?
    print("\n" + "=" * 120)
    print("ANÁLISIS DE FECHAS:")
    print("=" * 120)

    cursor.execute(
        """
    SELECT MIN(fecha_solicitud), MAX(fecha_solicitud)
    FROM requisiciones
    WHERE id BETWEEN 78 AND 106
    """
    )

    min_fecha, max_fecha = cursor.fetchone()

    if min_fecha:
        print(f"\nFechas en requisiciones 78-106:")
        print(f"  Mínima: {min_fecha}")
        print(f"  Máxima: {max_fecha}")

    print(f"\nFechas en Excel (de requisiciones a insertar):")
    if no_en_bd:
        min_excel = min([f[2] for f in no_en_bd])
        max_excel = max([f[2] for f in no_en_bd])

        if isinstance(min_excel, datetime):
            min_excel = min_excel.date()
        if isinstance(max_excel, datetime):
            max_excel = max_excel.date()

        print(f"  Mínima: {min_excel}")
        print(f"  Máxima: {max_excel}")

    conn.close()

    print("\n" + "=" * 120)
    print("FIN DEL ANÁLISIS")
    print("=" * 120 + "\n")


if __name__ == "__main__":
    main()
