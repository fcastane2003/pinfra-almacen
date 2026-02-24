#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
GENERADOR DE REPORTE DE DISCREPANCIAS ACTUALIZADO
Lee el Excel original y compara con datos actuales del sistema
"""

import sys
import os

os.environ["FLASK_ENV"] = "development"

from datetime import datetime
from app import app, db
from src.models.inventario import Producto
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# Desabilitar el servidor de desarrollo
app.config["ENV"] = "production"

EXCEL_PATH = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"
OUTPUT_PATH = (
    f'REPORTE_DISCREPANCIAS_ACTUALIZADO_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
)

print("\n" + "=" * 100)
print("GENERADOR DE REPORTE DE DISCREPANCIAS ACTUALIZADO")
print("=" * 100)

print("\n[1/3] Leyendo datos del Excel original...")
try:
    wb_original = openpyxl.load_workbook(EXCEL_PATH)
    ws_original = wb_original.active

    datos_excel = {}
    for row_idx in range(2, ws_original.max_row + 1):
        sku = ws_original.cell(row=row_idx, column=1).value
        nombre = ws_original.cell(row=row_idx, column=2).value
        inicial = ws_original.cell(row=row_idx, column=3).value
        oc = ws_original.cell(row=row_idx, column=4).value
        req = ws_original.cell(row=row_idx, column=5).value
        inventario_sistema = ws_original.cell(row=row_idx, column=6).value
        real = ws_original.cell(row=row_idx, column=7).value

        if sku and nombre:
            datos_excel[sku] = {
                "nombre": nombre,
                "inicial": inicial,
                "oc": oc,
                "req": req,
                "inventario_sistema_anterior": inventario_sistema,
                "real_excel": real,
            }

    print(f"✓ {len(datos_excel)} productos leídos del Excel original\n")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

print("[2/3] Leyendo datos actuales de la base de datos...")

with app.app_context():
    datos_actuales = {}

    for sku, datos_excel_item in datos_excel.items():
        producto = Producto.query.filter_by(sku=sku).first()

        if producto:
            stock_actual = float(producto.stock_actual) if producto.stock_actual else 0
            datos_actuales[sku] = {
                "nombre": producto.nombre,
                "stock_bd": stock_actual,
                "stock_excel": datos_excel_item["real_excel"],
                "diferencia": abs(
                    stock_actual
                    - (
                        datos_excel_item["real_excel"]
                        if isinstance(datos_excel_item["real_excel"], (int, float))
                        else 0
                    )
                ),
            }

    print(f"✓ {len(datos_actuales)} productos encontrados en BD\n")

print("[3/3] Generando reporte en Excel...")

# Crear nuevo workbook
wb_nuevo = openpyxl.Workbook()
ws = wb_nuevo.active
ws.title = "Discrepancias Actualizadas"

# Estilos
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=12)
pendiente_fill = PatternFill(
    start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
)
ok_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
center_align = Alignment(horizontal="center", vertical="center")
border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

# Encabezados
headers = [
    "SKU",
    "Nombre Producto",
    "Inicial",
    "OC",
    "Req",
    "Stock Sistema Anterior",
    "Stock Excel",
    "Stock Sistema Actual",
    "Diferencia",
    "Estado",
]

for col_idx, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col_idx)
    cell.value = header
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = center_align
    cell.border = border

# Datos
row_idx = 2
discrepancias_pendientes = 0
productos_corregidos = 0
pendientes_no_recibidos = 0

for sku in sorted(datos_excel.keys()):
    datos_excel_item = datos_excel[sku]

    if sku in datos_actuales:
        datos = datos_actuales[sku]
        stock_bd = datos["stock_bd"]
        stock_excel = datos_excel_item["real_excel"]

        # Determinar estado
        if stock_excel == "PENDIENTE":
            estado = "PENDIENTE"
            pendientes_no_recibidos += 1
            fill = pendiente_fill
        elif (
            abs(
                stock_bd - (stock_excel if isinstance(stock_excel, (int, float)) else 0)
            )
            < 0.001
        ):
            estado = "CORREGIDO"
            productos_corregidos += 1
            fill = ok_fill
        else:
            estado = "DISCREPANCIA"
            discrepancias_pendientes += 1
            fill = None

        # Escribir fila
        ws.cell(row=row_idx, column=1).value = sku
        ws.cell(row=row_idx, column=2).value = datos["nombre"]
        ws.cell(row=row_idx, column=3).value = datos_excel_item["inicial"]
        ws.cell(row=row_idx, column=4).value = datos_excel_item["oc"]
        ws.cell(row=row_idx, column=5).value = datos_excel_item["req"]
        ws.cell(row=row_idx, column=6).value = datos_excel_item[
            "inventario_sistema_anterior"
        ]
        ws.cell(row=row_idx, column=7).value = (
            stock_excel if stock_excel != "PENDIENTE" else "PENDIENTE"
        )
        ws.cell(row=row_idx, column=8).value = stock_bd
        ws.cell(row=row_idx, column=9).value = round(
            abs(
                stock_bd - (stock_excel if isinstance(stock_excel, (int, float)) else 0)
            ),
            2,
        )
        ws.cell(row=row_idx, column=10).value = estado

        # Aplicar estilos
        for col_idx in range(1, 11):
            cell = ws.cell(row=row_idx, column=col_idx)
            if fill:
                cell.fill = fill
            cell.border = border
            if col_idx >= 3:
                cell.alignment = center_align

        row_idx += 1

# Ajustar ancho de columnas
ws.column_dimensions["A"].width = 12
ws.column_dimensions["B"].width = 35
ws.column_dimensions["C"].width = 10
ws.column_dimensions["D"].width = 10
ws.column_dimensions["E"].width = 10
ws.column_dimensions["F"].width = 15
ws.column_dimensions["G"].width = 15
ws.column_dimensions["H"].width = 15
ws.column_dimensions["I"].width = 12
ws.column_dimensions["J"].width = 15

# Agregar hoja de resumen
ws_resumen = wb_nuevo.create_sheet("Resumen")

resumen_datos = [
    ["RESUMEN DE CORRECCIONES", ""],
    ["", ""],
    ["Productos corregidos", productos_corregidos],
    ["Discrepancias pendientes", discrepancias_pendientes],
    ["Productos sin recibir (PENDIENTE)", pendientes_no_recibidos],
    ["Total procesados", len(datos_excel)],
    ["", ""],
    ["REQUISICIONES BLOQUEADAS", ""],
    ["REQ-230126-025", "Stock insuficiente - PROD-027"],
    ["REQ-230126-035", "Stock insuficiente - PROD-068"],
    ["REQ-230126-039", "Stock insuficiente - PROD-068"],
    ["", ""],
    ["PRODUCTOS PENDIENTE (Sin recibir)", ""],
    ["PROD-086", "Disco Melamina 20"],
    ["PROD-087", "Disco Bonette 19"],
    ["PROD-098", "Cuñas de 3 Pulgadas"],
    ["PROD-099", "Espátula Flexible de 2 pulgadas"],
]

for row_idx, fila in enumerate(resumen_datos, 1):
    ws_resumen.cell(row=row_idx, column=1).value = fila[0]
    ws_resumen.cell(row=row_idx, column=2).value = fila[1]

    if row_idx in [1, 8, 13]:
        ws_resumen.cell(row=row_idx, column=1).font = Font(bold=True, size=12)
        ws_resumen.cell(row=row_idx, column=1).fill = header_fill
        ws_resumen.cell(row=row_idx, column=1).font = Font(bold=True, color="FFFFFF")

ws_resumen.column_dimensions["A"].width = 40
ws_resumen.column_dimensions["B"].width = 50

# Guardar
try:
    wb_nuevo.save(OUTPUT_PATH)
    print(f"✓ Reporte guardado: {OUTPUT_PATH}\n")
except Exception as e:
    print(f"✗ Error al guardar: {e}")
    sys.exit(1)

# Resumen
print("=" * 100)
print("✓ REPORTE GENERADO EXITOSAMENTE")
print("=" * 100)

print(
    f"""
ESTADÍSTICAS DE CORRECCIONES:
  
  ✓ Productos corregidos:        {productos_corregidos}
  ⚠️  Discrepancias pendientes:    {discrepancias_pendientes}
  ❌ Productos sin recibir:       {pendientes_no_recibidos}
  
  Total procesados:              {len(datos_excel)}

REQUISICIONES BLOQUEADAS (Requieren investigación):
  1. REQ-230126-025: Escoba plástico grande (PROD-027)
  2. REQ-230126-035: Pino del Bosque (PROD-068)
  3. REQ-230126-039: Pino del Bosque (PROD-068)

PRODUCTOS PENDIENTE (Aún no recibidos):
  1. PROD-086: Disco Melamina 20
  2. PROD-087: Disco Bonette 19
  3. PROD-098: Cuñas de 3 Pulgadas
  4. PROD-099: Espátula Flexible de 2 pulgadas

PRÓXIMOS PASOS:
  
  1. ✓ Stocks corregidos en BD
  2. → Revisar discrepancias pendientes (si existen)
  3. → Cambiar estado de 3 requisiciones (REQ-230126-025, 035, 039)
  4. → Marcar 4 productos como PENDIENTE en el sistema
"""
)

print(f"\nArchivo creado: {OUTPUT_PATH}\n")
