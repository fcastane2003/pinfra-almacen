#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CORRECCIÓN DEFINITIVA DE DUPLICADOS
Elimina todos los movimientos duplicados restantes
"""

import sqlite3
import sys
from datetime import datetime


def conectar_db():
    """Conectar a la base de datos"""
    return sqlite3.connect("instance/almacen_pinfra.db")


def obtener_duplicados():
    """Obtener todos los movimientos duplicados restantes"""
    conn = conectar_db()
    cursor = conn.cursor()

    # Consulta para encontrar duplicados - misma lógica que validaciones_preventivas.py
    query = """
    SELECT
        referencia_tipo,
        referencia_id,
        producto_id,
        tipo,
        COUNT(*) as total_duplicados,
        GROUP_CONCAT(id) as ids_duplicados,
        GROUP_CONCAT(cantidad) as cantidades,
        GROUP_CONCAT(fecha) as fechas
    FROM movimientos_inventario
    GROUP BY referencia_tipo, referencia_id, producto_id, tipo
    HAVING COUNT(*) > 1
    ORDER BY referencia_tipo, referencia_id, producto_id
    """

    cursor.execute(query)
    duplicados = cursor.fetchall()
    conn.close()

    return duplicados


def eliminar_duplicados_agresivos():
    """Eliminar duplicados de forma agresiva - mantener solo el primer movimiento de cada grupo"""
    conn = conectar_db()
    cursor = conn.cursor()

    print("=== ELIMINACIÓN AGRESIVA DE DUPLICADOS ===")

    duplicados = obtener_duplicados()
    total_eliminados = 0

    for dup in duplicados:
        (
            referencia_tipo,
            referencia_id,
            producto_id,
            tipo,
            total_dup,
            ids_str,
            cantidades_str,
            fechas_str,
        ) = dup
        ids = [int(x) for x in ids_str.split(",")]

        # Mantener el ID más pequeño (primero creado), eliminar los demás
        id_mantener = min(ids)
        ids_eliminar = [x for x in ids if x != id_mantener]

        print(
            f"Producto {producto_id} - {tipo} {referencia_tipo} {referencia_id}: {total_dup} duplicados"
        )
        print(f"  Cantidades: {cantidades_str}")
        print(f"  Fechas: {fechas_str}")
        print(f"  Manteniendo ID: {id_mantener}, Eliminando IDs: {ids_eliminar}")

        # Eliminar los duplicados
        for id_eliminar in ids_eliminar:
            cursor.execute(
                "DELETE FROM movimientos_inventario WHERE id = ?", (id_eliminar,)
            )
            total_eliminados += 1

    conn.commit()
    conn.close()

    print(f"\n✅ Eliminados {total_eliminados} movimientos duplicados")
    return total_eliminados


def verificar_resultados():
    """Verificar que no queden duplicados"""
    duplicados = obtener_duplicados()

    print("\n=== VERIFICACIÓN FINAL ===")
    print(f"Movimientos duplicados restantes: {len(duplicados)}")

    if len(duplicados) == 0:
        print("✅ ¡EXITO! No quedan movimientos duplicados")
    else:
        print("⚠️  Aún quedan duplicados:")
        for dup in duplicados:
            (
                referencia_tipo,
                referencia_id,
                producto_id,
                tipo,
                total_dup,
                ids_str,
                cantidades_str,
                fechas_str,
            ) = dup
            print(
                f"  Producto {producto_id}: {total_dup} duplicados de {tipo} {referencia_tipo} {referencia_id}"
            )

    return len(duplicados)


def main():
    print("=== CORRECCIÓN DEFINITIVA DE DUPLICADOS ===")
    print("Iniciando eliminación agresiva de duplicados...")

    # Obtener estado inicial
    duplicados_iniciales = len(obtener_duplicados())
    print(f"Duplicados iniciales: {duplicados_iniciales}")

    # Eliminar duplicados
    eliminados = eliminar_duplicados_agresivos()

    # Verificar resultados
    duplicados_finales = verificar_resultados()

    print("\n=== RESUMEN FINAL ===")
    print(f"Duplicados iniciales: {duplicados_iniciales}")
    print(f"Movimientos eliminados: {eliminados}")
    print(f"Duplicados finales: {duplicados_finales}")

    if duplicados_finales == 0:
        print("🎯 ¡CORRECCIÓN COMPLETA! Sistema limpio de duplicados")
        return 0
    else:
        print("⚠️  CORRECCIÓN PARCIAL: Aún quedan duplicados")
        return 1


if __name__ == "__main__":
    sys.exit(main())
