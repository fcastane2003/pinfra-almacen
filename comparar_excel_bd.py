#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para comparar inventario Excel con Base de Datos
y generar ajustes correctos
"""

import openpyxl
from app import create_app
from src.models import Producto


def comparar_inventarios():
    app = create_app()
    with app.app_context():
        # Cargar Excel
        wb = openpyxl.load_workbook("COMPARTIDOS/INVENTARIO_2025.xlsx")
        ws = wb.active

        # Crear diccionario con datos del Excel (SKU -> stock)
        excel_data = {}
        for idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            if idx > 1:  # Saltar encabezado
                sku = row[0]
                producto_nombre = row[1]
                stock = row[4]
                if sku:
                    excel_data[sku] = {"nombre": producto_nombre, "stock": stock}

        # Obtener productos BD
        productos_bd = Producto.query.all()

        print("=" * 120)
        print("COMPARACIÓN: INVENTARIO EXCEL vs BASE DE DATOS")
        print("=" * 120)
        print(f"Total productos en Excel: {len(excel_data)}")
        print(f"Total productos en BD: {len(productos_bd)}")
        print()

        # Analizar diferencias
        diferencias = []
        sin_cambios = []

        for prod in productos_bd:
            sku = prod.sku
            excel_stock = excel_data.get(sku)

            if excel_stock is None:
                print(f"[ERROR] SKU {sku} NO ENCONTRADO en Excel")
            else:
                excel_val = excel_stock["stock"]
                bd_val = prod.stock_actual

                if excel_val == bd_val:
                    sin_cambios.append(sku)
                else:
                    diferencias.append(
                        {
                            "id": prod.id,
                            "sku": sku,
                            "nombre": prod.nombre[:40],
                            "excel_stock": excel_val,
                            "bd_stock": bd_val,
                            "diferencia": bd_val - excel_val,
                        }
                    )

        print(f"Productos SIN cambios: {len(sin_cambios)}")
        print(f"Productos CON diferencias: {len(diferencias)}")
        print()

        if diferencias:
            print("PRODUCTOS CON DIFERENCIAS:")
            print("-" * 120)
            print(
                f'{"SKU":<12} | {"NOMBRE":<40} | {"EXCEL":<8} | {"BD":<8} | {"DIFF":<8} | {"ACCIÓN"}'
            )
            print("-" * 120)

            for diff in sorted(
                diferencias, key=lambda x: abs(x["diferencia"]), reverse=True
            ):
                accion = f"Cambiar {diff['bd_stock']} -> {diff['excel_stock']}"
                print(
                    f"{diff['sku']:<12} | {diff['nombre']:<40} | {diff['excel_stock']:<8} | {diff['bd_stock']:<8} | {diff['diferencia']:<+8} | {accion}"
                )

        print()
        print("=" * 120)

        return {
            "excel_count": len(excel_data),
            "bd_count": len(productos_bd),
            "sin_cambios": len(sin_cambios),
            "con_diferencias": len(diferencias),
            "diferencias": diferencias,
            "excel_data": excel_data,
        }


if __name__ == "__main__":
    resultado = comparar_inventarios()
