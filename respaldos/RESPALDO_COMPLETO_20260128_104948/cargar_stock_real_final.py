#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cargar Stock REAL del Excel al inventario
"""
import pandas as pd
from app import app, db
from src.models.inventario import Producto


def cargar_stock_real():
    """Carga Stock REAL desde Excel a stock_actual de productos"""

    excel_path = r"Archivos Compartidos\Inventario_COMPLETO.xlsx"

    print(f"\n[INICIANDO] Cargando Stock REAL desde: {excel_path}\n")

    # Leer Excel sin skiprows para ver estructura real
    df = pd.read_excel(excel_path, header=None)

    print(f"[OK] Excel cargado")
    print(f"[OK] Total filas: {len(df)}")

    # Fila 1 contiene los headers
    headers = df.iloc[1].tolist()
    print(f"[OK] Columnas encontradas: {headers}\n")

    # Buscar índice de "Stock REAL"
    stock_real_idx = None
    for idx, col in enumerate(headers):
        if isinstance(col, str) and "Stock REAL" in col:
            stock_real_idx = idx
            break

    if stock_real_idx is None:
        print(f"[ERROR] No se encontró columna 'Stock REAL'")
        return

    print(f"[OK] Columna 'Stock REAL' en posición: {stock_real_idx}\n")

    # Procesar con contexto de aplicación
    with app.app_context():
        productos_actualizados = 0
        productos_no_encontrados = 0

        print("[CARGANDO] Actualizando productos...\n")

        # Iniciar desde fila 2 (fila 0=título, fila 1=headers)
        for idx in range(2, len(df)):
            row = df.iloc[idx]

            # SKU está en la columna 0
            sku = str(row.iloc[0]).strip() if pd.notna(row.iloc[0]) else None
            stock_real = row.iloc[stock_real_idx]

            # Saltar si no hay SKU o Stock REAL
            if not sku or sku == "nan" or pd.isna(stock_real):
                continue

            try:
                # Buscar producto por SKU
                producto = Producto.query.filter_by(sku=sku).first()

                if producto:
                    producto.stock_actual = float(stock_real)
                    productos_actualizados += 1

                    if productos_actualizados % 10 == 0:
                        print(f"  [{productos_actualizados}] Productos procesados...")
                else:
                    productos_no_encontrados += 1
            except Exception as e:
                print(f"  [ERROR] {sku}: {str(e)}")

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
