#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
PASO 1 (REVISADO): Actualizar requisiciones 78-106
Estrategia: Primero cambiar temporalmente a NULL, luego a valores correctos
"""

import openpyxl
import sqlite3
from datetime import datetime


def conectar_bd():
    return sqlite3.connect("instance/almacen_pinfra.db")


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

    # Verificar datos antes de actualizar
    print("\n" + "-" * 100)
    print("PLAN DE ACTUALIZACIÓN:")
    print("-" * 100)
    print("1. Remover números antiguos (REQ-070126-*, REQ-120126-*, etc)")
    print("2. Actualizar con números correctos del auditoría")
    print("3. Actualizar fechas de solicitud")
    print("4. Verificar resultado")

    # Verificación previa
    print("\n" + "-" * 100)
    print("MUESTRA PREVIA (primeras 3 actualizaciones):")
    print("-" * 100)

    ids = sorted(requisiciones_a_actualizar.keys())[:3]

    for req_id in ids:
        data = requisiciones_a_actualizar[req_id]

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
    respuesta = input("¿Proceder con actualización? (SI/NO): ")

    if respuesta.upper() != "SI":
        print("\n❌ Operación cancelada")
        conn.close()
        return

    # ESTRATEGIA: Actualizar con valores temporales primero
    print("\n" + "=" * 100)
    print("EJECUTANDO ACTUALIZACIÓN EN 2 FASES...")
    print("=" * 100)

    # FASE 1: Limpiar números antiguos en 78-106
    print("\nFASE 1: Limpiar números antiguos...")
    cursor.execute(
        """
    UPDATE requisiciones
    SET numero = NULL
    WHERE id BETWEEN 78 AND 106
    """
    )
    conn.commit()
    print("✓ Números temporales limpiados")

    # FASE 2: Actualizar con números nuevos y fechas
    print("\nFASE 2: Insertar números y fechas correctas...")

    actualizadas = 0
    errores = 0

    for req_id, data in requisiciones_a_actualizar.items():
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

            actualizadas += 1

        except Exception as e:
            print(f"  ❌ Error REQ #{req_id}: {str(e)[:60]}")
            errores += 1

    conn.commit()

    print(f"\n✅ Actualizadas: {actualizadas}")
    if errores > 0:
        print(f"❌ Errores: {errores}")

    # Verificación post-actualización
    print("\n" + "=" * 100)
    print("VERIFICACIÓN FINAL (10 requisiciones actualizadas):")
    print("=" * 100)

    ids_muestra = sorted(requisiciones_a_actualizar.keys())[::3][:10]
    print(f"\n{'ID':<5} | {'NÚMERO':<20} | {'FECHA':<12}")
    print("-" * 42)

    for req_id in ids_muestra:
        cursor.execute(
            """
        SELECT id, numero, fecha_solicitud
        FROM requisiciones WHERE id = ?
        """,
            (req_id,),
        )

        result = cursor.fetchone()
        if result:
            fecha = result[2].split()[0] if result[2] else "---"
            print(f"{result[0]:<5} | {result[1]:<20} | {fecha:<12}")

    conn.close()

    print("\n" + "=" * 100)
    print("✅ PASO 1 COMPLETADO EXITOSAMENTE")
    print("=" * 100 + "\n")


if __name__ == "__main__":
    main()
