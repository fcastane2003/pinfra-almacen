#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script directo para actualizar la BD sin contexto de Flask
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = "instance/almacen_pinfra.db"


def conectar_db():
    """Conecta directamente a la BD"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def verificar_tabla_existe(conn, tabla):
    """Verifica si una tabla existe"""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tabla,)
    )
    return cursor.fetchone() is not None


def verificar_columna_existe(conn, tabla, columna):
    """Verifica si una columna existe en una tabla"""
    cursor = conn.cursor()
    cursor.execute(f"PRAGMA table_info({tabla})")
    columnas = [row[1] for row in cursor.fetchall()]
    return columna in columnas


def agregar_columna(conn, tabla, columna, tipo):
    """Agrega una columna si no existe"""
    cursor = conn.cursor()
    if not verificar_columna_existe(conn, tabla, columna):
        try:
            sql = f"ALTER TABLE {tabla} ADD COLUMN {columna} {tipo}"
            cursor.execute(sql)
            print(f"[OK] Columna {columna} agregada a {tabla}")
            return True
        except Exception as e:
            print(f"[ERROR] No se pudo agregar {columna}: {e}")
            return False
    else:
        print(f"[SKIP] Columna {columna} ya existe")
        return True


def crear_indices(conn):
    """Crea índices para performance"""
    cursor = conn.cursor()

    indices = [
        (
            "idx_req_detalle_lote",
            "requisiciones_detalle_lotes",
            "(requisicion_id, lote_id)",
        ),
        ("idx_lote_consumo", "requisiciones_detalle_lotes", "(lote_id, orden_consumo)"),
        ("idx_lote_entrada", "lotes", "(fecha_entrada)"),
        ("idx_lote_disponible", "lotes", "(cantidad_disponible)"),
    ]

    for nombre_idx, tabla, columnas in indices:
        try:
            sql = f"CREATE INDEX IF NOT EXISTS {nombre_idx} ON {tabla} {columnas}"
            cursor.execute(sql)
            print(f"[OK] Índice {nombre_idx} creado")
        except Exception as e:
            print(f"[WARN] Índice {nombre_idx}: {e}")


def main():
    print("=" * 60)
    print("MIGRACIÓN FIFO - ALMACÉN PINFRA")
    print("=" * 60)

    # Verificar que la BD existe
    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Base de datos no encontrada: {DB_PATH}")
        return 1

    try:
        conn = conectar_db()
        cursor = conn.cursor()

        print("\nPASO 1: Agregando columnas a tabla 'lotes'...")
        columnas_nuevas = [
            ("orden_compra_id", "INTEGER"),
            ("factura_id", "INTEGER"),
            ("numero_oc", "VARCHAR(50)"),
            ("numero_factura", "VARCHAR(50)"),
        ]

        for col, tipo in columnas_nuevas:
            agregar_columna(conn, "lotes", col, tipo)

        print("\nPASO 2: Verificando tabla 'requisiciones_detalle_lotes'...")
        if verificar_tabla_existe(conn, "requisiciones_detalle_lotes"):
            print("[OK] Tabla 'requisiciones_detalle_lotes' existe")
        else:
            print(
                "[ERROR] Tabla 'requisiciones_detalle_lotes' NO EXISTE - Se debe crear desde Flask"
            )
            conn.close()
            return 1

        print("\nPASO 3: Creando índices...")
        crear_indices(conn)

        print("\nPASO 4: Verificación final...")
        cursor.execute("SELECT COUNT(*) FROM lotes")
        lotes_count = cursor.fetchone()[0]
        print(f"[INFO] Total lotes en BD: {lotes_count}")

        cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle_lotes")
        consumos_count = cursor.fetchone()[0]
        print(
            f"[INFO] Total registros en requisiciones_detalle_lotes: {consumos_count}"
        )

        # Commit cambios
        conn.commit()

        print("\n" + "=" * 60)
        print("MIGRACIÓN COMPLETADA EXITOSAMENTE")
        print("=" * 60)
        print("\nPróximos pasos:")
        print("1. Actualizar endpoint de entrega en requisiciones")
        print("2. Integrar llamada a ServicioFIFO.procesar_consumo_fifo()")
        print("3. Crear endpoints para reportes FIFO")

        conn.close()
        return 0

    except Exception as e:
        print(f"[ERROR] Error fatal: {e}")
        return 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
