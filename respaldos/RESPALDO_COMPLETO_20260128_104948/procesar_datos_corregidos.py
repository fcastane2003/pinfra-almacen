"""
Script para leer, validar y actualizar 52 productos corregidos desde Excel
"""

import openpyxl
import os
from datetime import datetime
from app import db, create_app
from src.models.inventario import Producto


def main():
    ruta_archivo = r"Archivos Compartidos\Datos_Corregidos_primera_parte.xlsx"

    if not os.path.exists(ruta_archivo):
        print(f"[ERROR] Archivo no encontrado: {ruta_archivo}")
        return

    print(f"[OK] Leyendo archivo: {ruta_archivo}\n")

    # Leer Excel
    wb = openpyxl.load_workbook(ruta_archivo)
    ws = wb.active

    productos = []
    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if row[0] is None:
            break

        sku = str(row[0]).strip()
        nombre = str(row[1]).strip() if row[1] else ""
        oc_inicial = float(row[2]) if row[2] else 0
        oc_facturas = float(row[3]) if row[3] else 0
        req_entregadas = float(row[4]) if row[4] else 0
        stock_real = float(row[5]) if row[5] else 0
        estado = str(row[6]).strip() if row[6] else ""

        productos.append(
            {
                "row": row_idx,
                "sku": sku,
                "nombre": nombre,
                "oc_inicial": oc_inicial,
                "oc_facturas": oc_facturas,
                "req_entregadas": req_entregadas,
                "stock_real": stock_real,
                "estado": estado,
            }
        )

    print(f"[OK] Se leyeron {len(productos)} productos del Excel\n")

    app = create_app()
    with app.app_context():
        validados = 0
        errores_validacion = 0
        actualizados = 0
        no_encontrados = 0

        print("=" * 130)
        print("VALIDANDO Y ACTUALIZANDO PRODUCTOS")
        print("=" * 130)

        for prod in productos:
            sku = prod["sku"]
            stock_calc = (
                prod["oc_inicial"] + prod["oc_facturas"] - prod["req_entregadas"]
            )
            stock_real = prod["stock_real"]
            diferencia = abs(stock_calc - stock_real)

            # Validar fórmula
            if diferencia >= 0.01:
                print(f'\n[{prod["row"]}] {sku} - ERROR VALIDACION')
                print(
                    f"    Stock Calc: {stock_calc:.2f} vs Stock Real: {stock_real:.2f} (Diff: {diferencia:.2f})"
                )
                errores_validacion += 1
                continue

            # Buscar producto
            producto = Producto.query.filter_by(sku=sku).first()
            if not producto:
                print(f'\n[{prod["row"]}] {sku} - NO ENCONTRADO EN BD')
                no_encontrados += 1
                continue

            # Actualizar stock
            try:
                producto.stock_actual = stock_real
                db.session.commit()
                validados += 1
                actualizados += 1
                print(f'[{prod["row"]}] {sku:12} -> Stock: {stock_real:10.2f} OK')
            except Exception as e:
                db.session.rollback()
                print(f'[{prod["row"]}] {sku} - ERROR AL ACTUALIZAR: {str(e)}')
                errores_validacion += 1

        # Resumen
        print("\n" + "=" * 130)
        print("REPORTE FINAL")
        print("=" * 130)
        print(f"Total de productos: {len(productos)}")
        print(f"Validados y actualizados: {actualizados}")
        print(f"Errores de validación: {errores_validacion}")
        print(f"No encontrados en BD: {no_encontrados}")
        print(f'\nTiempo: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        print("=" * 130 + "\n")


if __name__ == "__main__":
    main()
