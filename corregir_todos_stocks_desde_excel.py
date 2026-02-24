"""
Script para actualizar todos los stocks desde REPORTE_DISCREPANCIAS.xlsx
"""

import os
import sys

# Suprimir logs de Flask/SQLAlchemy
os.environ["FLASK_ENV"] = "production"

import openpyxl
from flask import Flask
from src.database import db
from src.models.productos import Producto

# Crear app Flask
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pinfra.db"
app.config["SQLALCHEMY_ECHO"] = False
db.init_app(app)

# Cargar datos del Excel
ruta_excel = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"
wb = openpyxl.load_workbook(ruta_excel)
ws = wb.active

datos_excel = {}
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    real = ws.cell(row=row_idx, column=7).value

    if real == "PENDIENTE":
        datos_excel[sku] = "PENDIENTE"
    else:
        datos_excel[sku] = real or 0

# Ejecutar corrección
print("\n" + "=" * 120)
print("ACTUALIZAR TODOS LOS STOCKS DESDE EXCEL")
print("=" * 120)

with app.app_context():
    actualizados = 0
    pendientes_list = []
    no_encontrados = []

    for sku, valor in datos_excel.items():
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            no_encontrados.append(sku)
            continue

        if valor == "PENDIENTE":
            pendientes_list.append(sku)
            print(f"\n⏳ {sku}: {producto.nombre} - ESTADO: PENDIENTE (no actualizar)")
        else:
            stock_anterior = producto.stock_actual
            producto.stock_actual = float(valor)
            db.session.add(producto)
            actualizados += 1

            if abs(stock_anterior - valor) > 0:
                print(f"\n✓ {sku}: {producto.nombre}")
                print(
                    f"   Stock anterior: {stock_anterior:.2f} → Stock actual: {valor:.2f} (Δ {valor - stock_anterior:+.2f})"
                )

    # Hacer commit
    try:
        db.session.commit()
        print(f"\n" + "=" * 120)
        print("RESUMEN DE ACTUALIZACIÓN")
        print("=" * 120)
        print(f"\n✓ Productos actualizados: {actualizados}")
        print(f"⏳ Productos PENDIENTE (no actualizar): {len(pendientes_list)}")
        if pendientes_list:
            for sku in pendientes_list[:5]:
                print(f"   - {sku}")
            if len(pendientes_list) > 5:
                print(f"   ... y {len(pendientes_list) - 5} más")

        if no_encontrados:
            print(f"\n⚠️  Productos no encontrados en BD: {len(no_encontrados)}")
            for sku in no_encontrados[:5]:
                print(f"   - {sku}")

        print(f"\n[✓] ACTUALIZACIÓN COMPLETADA EXITOSAMENTE")

    except Exception as e:
        print(f"\n[✗] ERROR AL ACTUALIZAR: {e}")
        db.session.rollback()
        sys.exit(1)

print("\n" + "=" * 120 + "\n")
