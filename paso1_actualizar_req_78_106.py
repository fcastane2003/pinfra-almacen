#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PASO 1: Actualizar requisiciones 78-106 con datos correctos del reporte de auditoría
Solo actualiza: número de requisición, fecha_solicitud, solicitante_id
NO toca: productos, cantidades, estados
"""

import openpyxl
import sqlite3
from datetime import datetime


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


def obtener_solicitante_id(cursor, nombre_solicitante):
    """Obtiene ID de usuario por nombre"""
    if not nombre_solicitante:
        return None

    cursor.execute(
        """
    SELECT id FROM usuarios WHERE nombre = ?
    """,
        (nombre_solicitante,),
    )

    result = cursor.fetchone()
    return result[0] if result else None


def main():
    # Leer Excel
    wb = openpyxl.load_workbook(
        "Archivos Compartidos/REPORTE_AUDITORIA_REQUISICIONES.xlsx"
    )
    ws = wb.active

    conn = conectar_bd()
    cursor = conn.cursor()

    print("\n" + "=" * 100)
    print("PASO 1: ACTUALIZAR REQUISICIONES 78-106")
    print("=" * 100)

    # Extraer datos del Excel para requisiciones 78-106
    requisiciones_a_actualizar = {}

    for row_num, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        req_id = row[0]  # ID
        req_numero = row[1]  # Número (REQ-DDMMAA-NNN)
        fecha_solicitud = row[2]  # Fecha

        # Solo procesar IDs 78-106
        if 78 <= req_id <= 106:
            if req_id not in requisiciones_a_actualizar:
                requisiciones_a_actualizar[req_id] = {
                    "numero": req_numero,
                    "fecha_solicitud": fecha_solicitud,
                }

    print(f"\n✓ Requisiciones a actualizar: {len(requisiciones_a_actualizar)}")
    print(f"  Rango: 78-106")
    print(f"  Fuente: REPORTE_AUDITORIA_REQUISICIONES.xlsx")

    # Verificar datos antes de actualizar
    print("\n" + "-" * 100)
    print("VERIFICACIÓN PREVIA (primeras 3 y últimas 3 requisiciones a actualizar):")
    print("-" * 100)

    ids = sorted(requisiciones_a_actualizar.keys())
    muestra = ids[:3] + ids[-3:]

    for req_id in muestra:
        data = requisiciones_a_actualizar[req_id]

        # Obtener dato actual
        cursor.execute(
            """
        SELECT id, numero, fecha_solicitud
        FROM requisiciones WHERE id = ?
        """,
            (req_id,),
        )

        current = cursor.fetchone()

        if current:
            fecha_actual = current[2].split()[0] if current[2] else "---"
            fecha_nueva = (
                data["fecha_solicitud"].strftime("%Y-%m-%d")
                if isinstance(data["fecha_solicitud"], datetime)
                else str(data["fecha_solicitud"])
            )

            print(f"\nREQ #{req_id}:")
            print(f"  Número: {current[1]} → {data['numero']}")
            print(f"  Fecha:  {fecha_actual} → {fecha_nueva}")

    # Pedir confirmación
    print("\n" + "-" * 100)
    respuesta = input(
        "¿Deseas proceder con la actualización? (escriba 'SI' para confirmar): "
    )

    if respuesta.upper() != "SI":
        print("\n❌ Operación cancelada por el usuario")
        conn.close()
        return

    # Realizar actualizaciones
    print("\n" + "=" * 100)
    print("EJECUTANDO ACTUALIZACIONES...")
    print("=" * 100)

    actualizadas = 0
    errores = 0

    for req_id, data in requisiciones_a_actualizar.items():
        try:
            numero = data["numero"]
            fecha = data["fecha_solicitud"]

            # Convertir fecha a formato string si es datetime
            if isinstance(fecha, datetime):
                fecha_str = fecha.strftime("%Y-%m-%d")
            else:
                fecha_str = str(fecha)

            # Actualizar
            cursor.execute(
                """
            UPDATE requisiciones
            SET numero = ?, fecha_solicitud = ?
            WHERE id = ?
            """,
                (numero, fecha_str, req_id),
            )

            actualizadas += 1

        except Exception as e:
            print(f"❌ Error actualizando REQ #{req_id}: {e}")
            errores += 1

    # Commit
    conn.commit()

    print(f"\n✅ Actualizadas: {actualizadas}")
    print(f"❌ Errores: {errores}")

    # Verificación post-actualización
    print("\n" + "=" * 100)
    print("VERIFICACIÓN POST-ACTUALIZACIÓN (muestra de 5 requisiciones):")
    print("=" * 100)

    ids_muestra = [78, 85, 90, 100, 106]
    print(f"\n{'ID':<5} | {'NÚMERO':<20} | {'FECHA':<12} | {'ESTADO':<12}")
    print("-" * 55)

    for req_id in ids_muestra:
        cursor.execute(
            """
        SELECT id, numero, fecha_solicitud, estado
        FROM requisiciones WHERE id = ?
        """,
            (req_id,),
        )

        result = cursor.fetchone()
        if result:
            fecha = result[2].split()[0] if result[2] else "---"
            print(f"{result[0]:<5} | {result[1]:<20} | {fecha:<12} | {result[3]:<12}")

    conn.close()

    print("\n" + "=" * 100)
    print("✅ PASO 1 COMPLETADO")
    print("=" * 100 + "\n")


if __name__ == "__main__":
    main()
