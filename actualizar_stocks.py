#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para actualizar stocks de productos según INVENTARIO_2025.xlsx
"""

import openpyxl
from app import create_app
from src.models import Producto, db


def actualizar_stocks_desde_excel():
    app = create_app()
    with app.app_context():
        # Cargar Excel
        wb = openpyxl.load_workbook("COMPARTIDOS/INVENTARIO_2025.xlsx")
        ws = wb.active

        # Crear diccionario con datos correctos del Excel
        excel_data = {}
        for idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if idx > 1:  # Saltar encabezado
                sku = row[0]
                stock = row[4]
                if sku:
                    excel_data[sku] = stock

        # Obtener y actualizar productos
        productos_bd = Producto.query.all()
        actualizados = 0
        errores = []

        print("\n" + "=" * 80)
        print("ACTUALIZANDO STOCKS DESDE INVENTARIO_2025.xlsx")
        print("=" * 80)

        for prod in productos_bd:
            sku = prod.sku
            excel_stock = excel_data.get(sku)

            if excel_stock is None:
                errores.append(f"SKU {sku} no encontrado en Excel")
            elif prod.stock_actual != excel_stock:
                # Actualizar
                stock_anterior = prod.stock_actual
                prod.stock_actual = excel_stock
                actualizados += 1
                print(
                    f"[OK] {sku:<12} | {prod.nombre[:40]:<40} | {stock_anterior} -> {excel_stock}"
                )

        # Guardar cambios
        try:
            db.session.commit()
            print()
            print("=" * 80)
            print("[OK] ACTUALIZACION COMPLETADA")
            print(f"    Total productos actualizados: {actualizados}")
            if errores:
                print(f"    Errores encontrados: {len(errores)}")
                for error in errores[:5]:
                    print(f"      - {error}")
            print("=" * 80 + "\n")
            return True
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] No se pudieron guardar los cambios: {str(e)}")
            return False


if __name__ == "__main__":
    actualizar_stocks_desde_excel()
