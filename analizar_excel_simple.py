"""
Script simplificado para analizar discrepancias
"""

import pandas as pd
import sys
import os

# Suprimir logging
os.environ["FLASK_ENV"] = "production"

# Leer el archivo Excel
ARCHIVO_EXCEL = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\Inventario_COMPLETO.xlsx"

try:
    df = pd.read_excel(ARCHIVO_EXCEL, sheet_name=0)
    print("=" * 120)
    print("ANÁLISIS DE INVENTARIO - ARCHIVO EXCEL")
    print("=" * 120)
    print()

    print("COLUMNAS EN EL ARCHIVO:")
    print("-" * 80)
    for i, col in enumerate(df.columns):
        print(f"{i:2d}. {col}")
    print()

    print(f"Total de productos en archivo: {len(df)}")
    print()

    # Mostrar datos
    print("=" * 120)
    print("DATOS DE INVENTARIO (PRIMEROS 15 PRODUCTOS)")
    print("=" * 120)
    print()

    cols_mostrar = [
        "SKU",
        "Producto",
        "Stock Actual",
        "inicial",
        "REQ-Entre",
        "OC-INICIAL",
        "ENTREGADO",
        "DISPONIBLE",
        "Stock REAL",
    ]

    # Verificar qué columnas existen
    cols_validas = [col for col in cols_mostrar if col in df.columns]

    print(f"Mostrando columnas: {cols_validas}")
    print()

    # Mostrar datos
    for idx in range(min(15, len(df))):
        row = df.iloc[idx]
        print(f"\nProducto {idx + 1}:")
        for col in cols_validas:
            valor = row.get(col, "N/A")
            print(f"  {col:20s}: {valor}")

    print()
    print("=" * 120)
    print("ANÁLISIS DE DISCREPANCIAS")
    print("=" * 120)
    print()

    # Buscar discrepancias donde Stock Actual != Stock REAL
    if "Stock Actual" in df.columns and "Stock REAL" in df.columns:
        discrepancias = []
        for idx, row in df.iterrows():
            stock_actual = row.get("Stock Actual")
            stock_real = row.get("Stock REAL")
            sku = row.get("SKU")
            producto = row.get("Producto")

            try:
                stock_actual = float(stock_actual) if pd.notna(stock_actual) else 0
                stock_real = float(stock_real) if pd.notna(stock_real) else 0

                if abs(stock_actual - stock_real) > 0.01:
                    discrepancias.append(
                        {
                            "sku": sku,
                            "producto": producto,
                            "stock_actual": stock_actual,
                            "stock_real": stock_real,
                            "diferencia": stock_real - stock_actual,
                            "inicial": row.get("inicial"),
                            "oc_inicial": row.get("OC-INICIAL"),
                            "req_entre": row.get("REQ-Entre"),
                            "entregado": row.get("ENTREGADO"),
                            "disponible": row.get("DISPONIBLE"),
                        }
                    )
            except:
                pass

        print(f"Total de discrepancias encontradas: {len(discrepancias)}")
        print()

        print("DETALLE DE DISCREPANCIAS (Primeras 20):")
        print("-" * 150)
        print(
            f"{'SKU':<15} {'Producto':<45} {'Stock Act':<12} {'Stock REAL':<12} {'Diferencia':<12} {'Inicial':<10} {'OC-INI':<10}"
        )
        print("-" * 150)

        for disc in discrepancias[:20]:
            print(
                f"{str(disc['sku']):<15} {str(disc['producto']):<45} {disc['stock_actual']:<12.2f} {disc['stock_real']:<12.2f} {disc['diferencia']:<12+.2f} {str(disc['inicial']):<10} {str(disc['oc_inicial']):<10}"
            )

        print()

        # Guardar en JSON para análisis posterior
        import json

        with open("discrepancias_analisis.json", "w", encoding="utf-8") as f:
            json.dump(discrepancias, f, indent=2, ensure_ascii=False, default=str)
        print(f"✓ Discrepancias guardadas en 'discrepancias_analisis.json'")

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
