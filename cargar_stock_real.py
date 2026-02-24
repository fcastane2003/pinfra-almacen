#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cargar Stock REAL del Excel al inventario
"""
import sys
import pandas as pd
from app import app, db
from src.models.inventario import Producto


def cargar_stock_real():
    """Carga Stock REAL desde Excel a stock_actual de productos"""

    excel_path = r"Archivos Compartidos\Inventario_COMPLETO.xlsx"

    print(f"\n[INICIANDO] Cargando Stock REAL desde: {excel_path}\n")

    # Leer Excel saltando las dos primeras filas de encabezados
    df = pd.read_excel(excel_path, skiprows=2)

    print(f"[OK] Excel cargado")
    print(f"[OK] Columnas encontradas: {df.columns.tolist()}\n")

    # Buscar la columna "Stock REAL"
    stock_real_col = None
    for col in df.columns:
        if isinstance(col, str) and "Stock REAL" in col:
            stock_real_col = col
            break

    if not stock_real_col:
        print(f"[ERROR] No se encontró columna 'Stock REAL'")
        print(f"Columnas disponibles: {df.columns.tolist()}")
        return

    print(f"[OK] Columna 'Stock REAL' encontrada: {stock_real_col}\n")

    # Procesar con contexto de aplicación
    with app.app_context():
        productos_actualizados = 0
        productos_no_encontrados = 0

        print("[CARGANDO] Actualizando productos...\n")

        for idx, row in df.iterrows():
            # Buscar SKU en la primera columna
            sku = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else None
            stock_real = row[stock_real_col]

            # Saltar si no hay SKU o Stock REAL
            if not sku or sku == "nan" or pd.isna(stock_real):
                continue

            # Buscar producto por SKU
            producto = Producto.query.filter_by(sku=sku).first()

            if producto:
                producto.stock_actual = float(stock_real)
                productos_actualizados += 1

                if productos_actualizados % 10 == 0:
                    print(f"  [{productos_actualizados}] Productos procesados...")
            else:
                productos_no_encontrados += 1

        # Guardar cambios
        print(f"\n[OK] Guardando cambios en la base de datos...")
        db.session.commit()

        # Verificación final
        print(f"\n[VERIFY] Verificación final:")
        total_stock = db.session.query(db.func.sum(Producto.stock_actual)).scalar() or 0

        print(f"[OK] Total Stock: {total_stock} unidades")
        print(f"[OK] Productos actualizados: {productos_actualizados}")
        print(f"[OK] Productos no encontrados: {productos_no_encontrados}")

        print(f"\n[SUCCESS] ¡Carga completada exitosamente!")


if __name__ == "__main__":
    cargar_stock_real()
