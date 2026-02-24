#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Analizador de situación actual para requisiciones 78-106
Propósito: Entender qué datos tenemos y qué necesitamos
"""

import sqlite3
from datetime import datetime


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


def obtener_info_req(conexion, id_req):
    """Obtiene info detallada de una requisición"""
    cursor = conexion.cursor()

    query = """
    SELECT 
        r.id,
        r.numero,
        r.fecha_solicitud,
        u.nombre as solicitante_nombre,
        r.observaciones,
        r.estado,
        r.creado_en
    FROM requisiciones r
    LEFT JOIN usuarios u ON r.solicitante_id = u.id
    WHERE r.id = ?
    """

    cursor.execute(query, (id_req,))
    return cursor.fetchone()


def main():
    conn = conectar_bd()
    cursor = conn.cursor()

    print("\n" + "=" * 80)
    print("ANÁLISIS SITUACIÓN REQUISICIONES 78-100")
    print("=" * 80)

    # Verificar requisiciones 78-100
    print("\n📋 ESTADO ACTUAL DE REQUISICIONES 78-100:")
    print("-" * 80)

    cursor.execute(
        """
    SELECT COUNT(*) FROM requisiciones WHERE id BETWEEN 78 AND 100
    """
    )
    count_78_100 = cursor.fetchone()[0]
    print(f"Total de requisiciones en rango 78-100: {count_78_100}")

    # Ver datos de algunas requisiciones
    print("\n🔍 MUESTRA DE DATOS (Requisiciones 78, 85, 90, 100):")
    print("-" * 80)

    for id_req in [78, 85, 90, 100]:
        info = obtener_info_req(conn, id_req)
        if info:
            print(f"\n✓ REQ #{info[0]} (Número: {info[1]})")
            print(f"  Solicitante: {info[3]}")
            print(f"  Fecha solicitud: {info[2]}")
            print(f"  Estado: {info[5]}")
            print(f"  Creado: {info[6]}")
        else:
            print(f"\n✗ REQ #{id_req} - NO EXISTE")

    # Verificar el total de requisiciones
    cursor.execute("SELECT COUNT(*) FROM requisiciones")
    total_req = cursor.fetchone()[0]

    print("\n\n📊 RESUMEN GENERAL:")
    print("-" * 80)
    print(f"Total de requisiciones en BD: {total_req}")

    # Ver último ID
    cursor.execute("SELECT MAX(id) FROM requisiciones")
    max_id = cursor.fetchone()[0]
    print(f"ID máximo en BD: {max_id}")

    # Contar por rango
    cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE id <= 77")
    count_1_77 = cursor.fetchone()[0]

    print(
        f"\nRequisiciones 1-77: {count_1_77} (estado: {'✓ CORRECTO' if count_1_77 == 77 else '❌ INCORRECTO'})"
    )
    print(f"Requisiciones 78-100: {count_78_100}")
    print(f"Requisiciones >100: {total_req - count_1_77 - count_78_100}")

    # Verificar solicitantes en rango 78-100
    print("\n\n👥 ANÁLISIS DE SOLICITANTES EN 78-100:")
    print("-" * 80)

    cursor.execute(
        """
    SELECT DISTINCT solicitante_id, u.nombre, COUNT(*) as cantidad
    FROM requisiciones r
    LEFT JOIN usuarios u ON r.solicitante_id = u.id
    WHERE r.id BETWEEN 78 AND 100
    GROUP BY solicitante_id
    ORDER BY solicitante_id
    """
    )

    solicitantes = cursor.fetchall()
    if solicitantes:
        for solicitante_id, nombre, cantidad in solicitantes:
            print(
                f"  ID {solicitante_id}: {nombre or 'SIN NOMBRE'} ({cantidad} requisiciones)"
            )

    # Verificar Excel
    print("\n\n📊 VERIFICACIÓN DEL EXCEL (REQ-PENDIENTES.xlsx):")
    print("-" * 80)

    try:
        import openpyxl

        wb = openpyxl.load_workbook("Archivos Compartidos/REQ-PENDIENTES.xlsx")
        ws = wb.active

        rows_in_excel = 0
        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[1] is not None:  # Column B has folio
                rows_in_excel += 1

        print(f"Total de filas en Excel (REQ-PENDIENTES): {rows_in_excel}")
        print("\nPrimeras 3 filas del Excel:")
        for i, row in enumerate(
            ws.iter_rows(min_row=2, max_row=4, values_only=True), 1
        ):
            print(f"  Row {i}: Item={row[0]}, Folio={row[1]}, Fecha={row[2]}")

    except Exception as e:
        print(f"Error al leer Excel: {e}")

    # Conclusión
    print("\n\n📝 CONCLUSIÓN:")
    print("-" * 80)
    print(
        f"""
La situación es:
1. Tienes {count_1_77} requisiciones (1-77) que están CORRECTAS ✓
2. Tienes {count_78_100} requisiciones (78-100) que tienen SOLICITANTES INCORRECTOS
3. Excel tiene {rows_in_excel} nuevas requisiciones que NO están en BD
   - Estas deberían ser IDs 78-{77+rows_in_excel}
   - Pero tienen folios incorrectos (REQ-230126 en vez de REQ-DDMMAA)

PLAN A SEGUIR:
- Mantener: Requisiciones 1-77 (CORRECTAS)
- Reemplazar: Requisiciones 78-100 con datos correctos del Excel
- Adicionar: Requisiciones 101-106+ si Excel tiene más de 23 items

NECESITAMOS DEL USUARIO:
1. Confirmación de solicitantes para las 29 requisiciones del Excel
2. Confirmación de si se deben eliminar las 78-100 actuales
3. Mapeo correcto de folio por fecha
    """
    )

    conn.close()


if __name__ == "__main__":
    main()
