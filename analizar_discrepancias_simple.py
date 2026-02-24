"""
Análisis sin caracteres especiales - compatible con Windows
"""

import openpyxl
import sys
import os
from app import app, db
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle
import json

# Suprimir logs
import logging

logging.getLogger("sqlalchemy.engine").setLevel(logging.CRITICAL)

ARCHIVO_EXCEL = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\Inventario_COMPLETO.xlsx"

print("=" * 120)
print("ANALISIS DE DISCREPANCIAS - EXCEL vs BASE DE DATOS")
print("=" * 120)
print()

try:
    # Cargar Excel
    wb = openpyxl.load_workbook(ARCHIVO_EXCEL)
    ws = wb["Inventario"]

    # Leer datos del Excel
    datos_excel = {}
    for row_idx in range(3, ws.max_row + 1):
        sku = ws.cell(row_idx, 1).value
        if not sku:
            continue

        datos_excel[sku] = {
            "producto": ws.cell(row_idx, 2).value,
            "stock_actual": ws.cell(row_idx, 3).value,
            "inicial": ws.cell(row_idx, 4).value,
            "req_entre": ws.cell(row_idx, 5).value,
            "oc_inicial": ws.cell(row_idx, 6).value,
            "entregado": ws.cell(row_idx, 7).value,
            "disponible": ws.cell(row_idx, 8).value,
            "stock_real": ws.cell(row_idx, 9).value,
        }

    print("[OK] Datos cargados del Excel: %d productos" % len(datos_excel))
    print()

    # Conectar a BD
    with app.app_context():
        productos_db = {p.sku: p for p in Producto.query.all()}
        print("[OK] Productos en base de datos: %d" % len(productos_db))
        print()

        # Análisis de discrepancias
        print("=" * 120)
        print("DISCREPANCIAS ENCONTRADAS (STOCK ACTUAL BD vs STOCK REAL EXCEL)")
        print("=" * 120)
        print()

        discrepancias = []

        for sku, excel_data in datos_excel.items():
            if sku not in productos_db:
                continue

            prod = productos_db[sku]
            stock_real_excel = excel_data["stock_real"]
            stock_actual_bd = prod.stock_actual

            try:
                stock_real_excel = float(stock_real_excel) if stock_real_excel else 0
                stock_actual_bd = float(stock_actual_bd) if stock_actual_bd else 0
            except:
                continue

            diferencia = stock_real_excel - stock_actual_bd

            if abs(diferencia) > 0.01:
                discrepancias.append(
                    {
                        "sku": sku,
                        "producto": excel_data["producto"],
                        "stock_actual_bd": stock_actual_bd,
                        "stock_real_excel": stock_real_excel,
                        "diferencia": diferencia,
                        "inicial_excel": excel_data["inicial"],
                        "oc_inicial_excel": excel_data["oc_inicial"],
                        "req_entre_excel": excel_data["req_entre"],
                        "entregado_excel": excel_data["entregado"],
                        "disponible_excel": excel_data["disponible"],
                    }
                )

        print("Total de discrepancias: %d" % len(discrepancias))
        print()

        # Mostrar encabezados
        print("-" * 140)
        print(
            "%-15s %-40s %-12s %-12s %-12s %-10s %-10s %-10s"
            % (
                "SKU",
                "Producto",
                "Stock BD",
                "Stock REAL",
                "Diferencia",
                "Inicial",
                "OC-INICIAL",
                "REQ-ENTRE",
            )
        )
        print("-" * 140)

        for disc in sorted(
            discrepancias, key=lambda x: abs(x["diferencia"]), reverse=True
        ):
            prod_nombre = str(disc["producto"])[:40]
            print(
                "%-15s %-40s %12.2f %12.2f %+12.2f %-10s %-10s %-10s"
                % (
                    disc["sku"],
                    prod_nombre,
                    disc["stock_actual_bd"],
                    disc["stock_real_excel"],
                    disc["diferencia"],
                    str(disc["inicial_excel"]),
                    str(disc["oc_inicial_excel"]),
                    str(disc["req_entre_excel"]),
                )
            )

        print()

        # Guardar en JSON
        with open("discrepancias_analisis.json", "w", encoding="utf-8") as f:
            json.dump(discrepancias, f, indent=2, ensure_ascii=False, default=str)

        print("[OK] Análisis guardado en 'discrepancias_analisis.json'")
        print()

        # Resumen
        print("=" * 120)
        print("RESUMEN EJECUTIVO")
        print("=" * 120)
        print()
        print("Total de discrepancias encontradas: %d" % len(discrepancias))

        # Calcular diferencia total
        diff_total = sum(abs(d["diferencia"]) for d in discrepancias)
        print("Diferencia total acumulada: %.2f unidades" % diff_total)

        # Mayoría de discrepancias positivas o negativas
        positivas = sum(1 for d in discrepancias if d["diferencia"] > 0)
        negativas = sum(1 for d in discrepancias if d["diferencia"] < 0)
        print("Discrepancias positivas (falta stock): %d" % positivas)
        print("Discrepancias negativas (hay mas stock): %d" % negativas)
        print()

except Exception as e:
    print("[ERROR] %s" % str(e))
    import traceback

    traceback.print_exc()
