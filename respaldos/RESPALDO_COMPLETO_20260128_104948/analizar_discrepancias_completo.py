"""
Script para analizar discrepancias entre el archivo Excel y la base de datos
y generar un plan de corrección
"""

import pandas as pd
import openpyxl
from app import app, db
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from datetime import datetime
import json

# Ruta del archivo Excel
ARCHIVO_EXCEL = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\Inventario_COMPLETO.xlsx"

print("=" * 100)
print("ANÁLISIS DE DISCREPANCIAS - ALMACÉN PINFRA")
print("=" * 100)
print()

# Leer el archivo Excel
try:
    # Leer la hoja principal del inventario
    df_excel = pd.read_excel(ARCHIVO_EXCEL, sheet_name=0)
    print(f"✓ Archivo Excel cargado exitosamente")
    print(f"  Total de productos en Excel: {len(df_excel)}")
    print(f"  Columnas disponibles: {list(df_excel.columns)}")
    print()
except Exception as e:
    print(f"✗ Error al leer Excel: {e}")
    exit(1)

# Conectar a la base de datos
with app.app_context():
    # Análisis 1: ÓRDENES DE COMPRA
    print("=" * 100)
    print("1. ANÁLISIS DE ÓRDENES DE COMPRA / FACTURAS")
    print("=" * 100)
    print()

    oc_db = OrdenCompra.query.all()
    print(f"Total de OC en base de datos: {len(oc_db)}")
    print()

    print("Órdenes de Compra en base de datos:")
    print("-" * 80)
    print(f"{'OC':<15} {'Proveedor':<40} {'Fecha':<15} {'Estado':<15} {'Total':<12}")
    print("-" * 80)

    oc_totales = {}
    for oc in oc_db:
        total_oc = 0
        for detalle in oc.detalles:
            total_oc += float(detalle.cantidad) * float(detalle.precio_unitario)
        oc_totales[oc.numero] = total_oc

        print(
            f"{oc.numero:<15} {(oc.proveedor.nombre if oc.proveedor else 'N/A'):<40} "
            f"{oc.fecha_orden.strftime('%d/%m/%Y') if oc.fecha_orden else 'N/A':<15} "
            f"{oc.estado:<15} ${total_oc:,.2f}"
        )

    print()
    print(f"Total en OC: ${sum(oc_totales.values()):,.2f}")
    print()

    # Análisis 2: REQUISICIONES
    print("=" * 100)
    print("2. ANÁLISIS DE REQUISICIONES")
    print("=" * 100)
    print()

    req_db = Requisicion.query.filter_by(estado="Entregada").all()
    print(f"Total de Requisiciones ENTREGADAS en base de datos: {len(req_db)}")
    print()

    # Análisis por producto - requisiciones
    req_por_producto = {}
    for req in req_db:
        for detalle in req.detalles:
            if detalle.producto_id not in req_por_producto:
                req_por_producto[detalle.producto_id] = {
                    "nombre": detalle.producto.nombre if detalle.producto else "N/A",
                    "solicitado": 0,
                    "entregado": 0,
                    "requisiciones": [],
                }
            req_por_producto[detalle.producto_id]["solicitado"] += (
                float(detalle.cantidad_solicitada) if detalle.cantidad_solicitada else 0
            )
            req_por_producto[detalle.producto_id]["entregado"] += (
                float(detalle.cantidad_entregada) if detalle.cantidad_entregada else 0
            )
            req_por_producto[detalle.producto_id]["requisiciones"].append(
                {
                    "numero": req.numero,
                    "fecha": (
                        req.fecha_entrega.strftime("%d/%m/%Y")
                        if req.fecha_entrega
                        else "N/A"
                    ),
                    "solicitado": (
                        float(detalle.cantidad_solicitada)
                        if detalle.cantidad_solicitada
                        else 0
                    ),
                    "entregado": (
                        float(detalle.cantidad_entregada)
                        if detalle.cantidad_entregada
                        else 0
                    ),
                }
            )

    print("Resumen de Requisiciones por Producto (primeros 20):")
    print("-" * 100)
    print(f"{'Producto':<50} {'Solicitado':<15} {'Entregado':<15} {'# REQ':<8}")
    print("-" * 100)

    for prod_id, datos in list(req_por_producto.items())[:20]:
        print(
            f"{datos['nombre']:<50} {datos['solicitado']:<15.2f} {datos['entregado']:<15.2f} {len(datos['requisiciones']):<8}"
        )

    print()
    print(f"Total de productos con requisiciones: {len(req_por_producto)}")
    print()

    # Análisis 3: COMPARAR CON EXCEL
    print("=" * 100)
    print("3. ANÁLISIS DE DISCREPANCIAS - EXCEL vs BASE DE DATOS")
    print("=" * 100)
    print()

    # Mostrar columnas del Excel para entender la estructura
    print("Columnas en Excel:")
    for i, col in enumerate(df_excel.columns):
        print(f"  {i}: {col}")
    print()

    # Mostrar primeras filas del Excel
    print("Primeras 5 filas del Excel:")
    print("-" * 100)
    for idx, row in df_excel.head(5).iterrows():
        print(f"\nFila {idx + 2}:")
        for col in df_excel.columns:
            valor = row[col]
            print(f"  {col}: {valor}")

    print()

    # Análisis de Stock REAL
    print("=" * 100)
    print("4. ANÁLISIS DE STOCK REAL (DE EXCEL)")
    print("=" * 100)
    print()

    # Buscar columna Stock REAL
    stock_real_col = None
    for col in df_excel.columns:
        if "Stock REAL" in str(col):
            stock_real_col = col
            break

    if stock_real_col:
        print(f"✓ Encontrada columna 'Stock REAL': {stock_real_col}")
        print()

        # Mostrar comparativa
        print("Comparativa de Stock Actual vs Stock REAL (primeros 20 productos):")
        print("-" * 120)
        print(
            f"{'SKU':<15} {'Producto':<40} {'Stock Act':<12} {'Stock REAL':<12} {'Diferencia':<12} {'Estado':<15}"
        )
        print("-" * 120)

        discrepancias = []
        for idx, row in df_excel.head(20).iterrows():
            stock_actual = row.get("Stock Actual", 0)
            stock_real = row.get(stock_real_col, 0)
            sku = row.get("SKU", "N/A")
            producto = row.get("Producto", "N/A")

            try:
                stock_actual = float(stock_actual) if pd.notna(stock_actual) else 0
                stock_real = float(stock_real) if pd.notna(stock_real) else 0
            except:
                continue

            diferencia = stock_real - stock_actual
            estado = "✓ OK" if abs(diferencia) < 0.01 else "⚠ DIFERENCIA"

            if abs(diferencia) > 0.01:
                discrepancias.append(
                    {
                        "sku": sku,
                        "producto": producto,
                        "stock_actual": stock_actual,
                        "stock_real": stock_real,
                        "diferencia": diferencia,
                    }
                )

            print(
                f"{str(sku):<15} {str(producto):<40} {stock_actual:<12.2f} {stock_real:<12.2f} {diferencia:<12.2f} {estado:<15}"
            )

        print()
        print(
            f"Total de discrepancias encontradas (primeras 20 filas): {len(discrepancias)}"
        )

        if discrepancias:
            print()
            print("Discrepancias detectadas:")
            print("-" * 80)
            for disc in discrepancias[:10]:
                print(f"  {disc['sku']}: {disc['producto']}")
                print(
                    f"    Stock Actual: {disc['stock_actual']}, Stock REAL: {disc['stock_real']}, Diferencia: {disc['diferencia']:+.2f}"
                )
    else:
        print("✗ No se encontró columna 'Stock REAL' en el archivo Excel")

    print()
    print("=" * 100)
    print("ANÁLISIS COMPLETADO")
    print("=" * 100)
