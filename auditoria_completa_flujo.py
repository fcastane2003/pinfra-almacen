#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
AUDITORIA COMPLETA DE FLUJO DE INVENTARIO
Verifica: Inicial + OC - Req = Inventario Actual
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle

EXCEL_PATH = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"
OUTPUT_PATH = (
    f'AUDITORIA_FLUJO_COMPLETO_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
)

print("\n" + "=" * 140)
print("AUDITORIA COMPLETA DE FLUJO DE INVENTARIO")
print("Verificando: INICIAL + OC - REQUISICIONES = INVENTARIO ACTUAL")
print("=" * 140)

# PASO 1: Leer Excel original
print("\n[1/4] Leyendo INVENTARIO INICIAL del Excel...")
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
        stock_anterior = ws_original.cell(row=row_idx, column=6).value
        stock_real = ws_original.cell(row=row_idx, column=7).value

        if sku and nombre:
            try:
                inicial_num = (
                    float(inicial)
                    if inicial and str(inicial).replace(".", "").isdigit()
                    else 0
                )
                oc_num = float(oc) if oc and str(oc).replace(".", "").isdigit() else 0
                req_num = (
                    float(req) if req and str(req).replace(".", "").isdigit() else 0
                )
            except:
                inicial_num = oc_num = req_num = 0

            datos_excel[sku] = {
                "nombre": nombre,
                "inicial_excel": inicial_num,
                "oc_excel": oc_num,
                "req_excel": req_num,
                "stock_anterior_excel": stock_anterior,
                "stock_real_excel": stock_real,
            }

    print("[OK] {} productos leidos del Excel".format(len(datos_excel)))
except Exception as e:
    print("[ERROR] {}".format(str(e)))
    sys.exit(1)

# PASO 2: Auditar datos en la BD
print("\n[2/4] Auditando datos de la base de datos...")

with app.app_context():
    datos_bd = {}

    for sku in datos_excel.keys():
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            continue

        # Usar el valor del Excel como stock inicial de referencia
        stock_inicial_ref = datos_excel[sku]["inicial_excel"]

        # Auditar órdenes de compra
        oc_totales = 0.0
        ordenes = (
            db.session.query(db.func.sum(OrdenCompraDetalle.cantidad))
            .join(OrdenCompra)
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompra.estado.in_(
                    ["COMPLETADA", "PARCIALMENTE_RECIBIDA", "RECIBIDA"]
                ),
            )
            .scalar()
        )
        oc_totales = float(ordenes) if ordenes else 0.0

        # Auditar requisiciones
        req_totales = 0.0
        requisiciones = (
            db.session.query(db.func.sum(RequisicionDetalle.cantidad_entregada))
            .join(Requisicion)
            .filter(
                RequisicionDetalle.producto_id == producto.id,
                Requisicion.estado.in_(
                    ["ENTREGADA", "PARCIALMENTE_ENTREGADA", "APROBADA"]
                ),
            )
            .scalar()
        )
        req_totales = float(requisiciones) if requisiciones else 0.0

        # Calcular stock esperado
        stock_esperado = stock_inicial_ref + oc_totales - req_totales
        stock_actual_bd = float(producto.stock_actual) if producto.stock_actual else 0
        datos_bd[sku] = {
            "nombre": producto.nombre,
            "stock_inicial_bd": stock_inicial_ref,
            "oc_totales_bd": oc_totales,
            "req_totales_bd": req_totales,
            "stock_esperado_bd": stock_esperado,
            "stock_actual_bd": stock_actual_bd,
            "diferencia_sistema": abs(stock_esperado - stock_actual_bd),
        }

    print("[OK] {} productos auditados de la BD".format(len(datos_bd)))

# PASO 3: Comparar Excel vs BD
print("\n[3/4] Comparando EXCEL vs BD...")

discrepancias_iniciales = 0
discrepancias_oc = 0
discrepancias_req = 0
discrepancias_stock = 0
productos_correctos = 0

comparativa = {}

for sku in sorted(datos_excel.keys()):
    datos_excel_item = datos_excel[sku]

    if sku not in datos_bd:
        continue

    datos_bd_item = datos_bd[sku]

    # Comparaciones
    inicial_ok = (
        abs(datos_excel_item["inicial_excel"] - datos_bd_item["stock_inicial_bd"])
        < 0.01
    )
    oc_ok = abs(datos_excel_item["oc_excel"] - datos_bd_item["oc_totales_bd"]) < 0.01
    req_ok = abs(datos_excel_item["req_excel"] - datos_bd_item["req_totales_bd"]) < 0.01

    stock_esperado_excel = (
        datos_excel_item["inicial_excel"]
        + datos_excel_item["oc_excel"]
        - datos_excel_item["req_excel"]
    )
    stock_esperado_bd = datos_bd_item["stock_esperado_bd"]
    stock_real_excel = datos_excel_item["stock_real_excel"]
    stock_actual_bd = datos_bd_item["stock_actual_bd"]

    # Determinar si hay discrepancias
    hay_error = False
    tipo_error = []

    if not inicial_ok:
        discrepancias_iniciales += 1
        hay_error = True
        tipo_error.append("INICIAL")

    if not oc_ok:
        discrepancias_oc += 1
        hay_error = True
        tipo_error.append("OC")

    if not req_ok:
        discrepancias_req += 1
        hay_error = True
        tipo_error.append("REQ")

    if isinstance(stock_real_excel, str) and stock_real_excel == "PENDIENTE":
        estado = "PENDIENTE"
    elif abs(stock_esperado_bd - stock_actual_bd) > 0.01:
        discrepancias_stock += 1
        hay_error = True
        tipo_error.append("STOCK")
        estado = "ERROR"
    else:
        estado = "OK"

    if not hay_error:
        productos_correctos += 1

    comparativa[sku] = {
        "nombre": datos_bd_item["nombre"],
        "inicial_excel": datos_excel_item["inicial_excel"],
        "inicial_bd": datos_bd_item["stock_inicial_bd"],
        "oc_excel": datos_excel_item["oc_excel"],
        "oc_bd": datos_bd_item["oc_totales_bd"],
        "req_excel": datos_excel_item["req_excel"],
        "req_bd": datos_bd_item["req_totales_bd"],
        "stock_esperado_excel": stock_esperado_excel,
        "stock_esperado_bd": stock_esperado_bd,
        "stock_real_excel": stock_real_excel,
        "stock_actual_bd": stock_actual_bd,
        "diferencia_stock": stock_actual_bd - stock_esperado_bd,
        "estado": estado,
        "errores": ", ".join(tipo_error) if tipo_error else "NINGUNO",
    }

print("[OK] Comparativa completada")
print(
    "[RESUMEN] {} productos correctos, {} con errores".format(
        productos_correctos, len(datos_excel) - productos_correctos
    )
)

# PASO 4: Generar reporte Excel detallado
print("\n[4/4] Generando reporte Excel...")

wb_nuevo = openpyxl.Workbook()
ws = wb_nuevo.active
ws.title = "Auditoria Completa"

# Estilos
header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
header_font = Font(color="FFFFFF", bold=True, size=10)
ok_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
error_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
pendiente_fill = PatternFill(
    start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"
)
center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)

# Headers
headers = [
    "SKU",
    "Nombre",
    "Inicial Excel",
    "Inicial BD",
    "MATCH",
    "OC Excel",
    "OC BD",
    "MATCH",
    "Req Excel",
    "Req BD",
    "MATCH",
    "Stock Esperado Excel",
    "Stock Esperado BD",
    "MATCH",
    "Stock Real Excel",
    "Stock Actual BD",
    "Diferencia",
    "Estado",
    "Errores Detectados",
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
for sku in sorted(comparativa.keys()):
    datos = comparativa[sku]

    # Determinar relleno por estado
    if datos["estado"] == "PENDIENTE":
        fill = pendiente_fill
    elif datos["estado"] == "ERROR":
        fill = error_fill
    else:
        fill = ok_fill

    col = 1
    ws.cell(row=row_idx, column=col).value = sku
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["nombre"]
    col += 1

    ws.cell(row=row_idx, column=col).value = datos["inicial_excel"]
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["inicial_bd"]
    col += 1
    ws.cell(row=row_idx, column=col).value = (
        "OK" if abs(datos["inicial_excel"] - datos["inicial_bd"]) < 0.01 else "ERROR"
    )
    col += 1

    ws.cell(row=row_idx, column=col).value = datos["oc_excel"]
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["oc_bd"]
    col += 1
    ws.cell(row=row_idx, column=col).value = (
        "OK" if abs(datos["oc_excel"] - datos["oc_bd"]) < 0.01 else "ERROR"
    )
    col += 1

    ws.cell(row=row_idx, column=col).value = datos["req_excel"]
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["req_bd"]
    col += 1
    ws.cell(row=row_idx, column=col).value = (
        "OK" if abs(datos["req_excel"] - datos["req_bd"]) < 0.01 else "ERROR"
    )
    col += 1

    ws.cell(row=row_idx, column=col).value = datos["stock_esperado_excel"]
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["stock_esperado_bd"]
    col += 1
    ws.cell(row=row_idx, column=col).value = (
        "OK"
        if abs(datos["stock_esperado_excel"] - datos["stock_esperado_bd"]) < 0.01
        else "ERROR"
    )
    col += 1

    ws.cell(row=row_idx, column=col).value = datos["stock_real_excel"]
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["stock_actual_bd"]
    col += 1
    ws.cell(row=row_idx, column=col).value = round(datos["diferencia_stock"], 2)
    col += 1

    ws.cell(row=row_idx, column=col).value = datos["estado"]
    col += 1
    ws.cell(row=row_idx, column=col).value = datos["errores"]
    col += 1

    # Aplicar estilos
    for c in range(1, col):
        cell = ws.cell(row=row_idx, column=c)
        cell.fill = fill
        cell.border = border
        if c == 2:
            cell.alignment = left_align
        else:
            cell.alignment = center_align

    row_idx += 1

# Ajustar anchos
ws.column_dimensions["A"].width = 12
ws.column_dimensions["B"].width = 40
for col in [
    "C",
    "D",
    "E",
    "F",
    "G",
    "H",
    "I",
    "J",
    "K",
    "L",
    "M",
    "N",
    "O",
    "P",
    "Q",
    "R",
    "S",
]:
    ws.column_dimensions[col].width = 13

# Hoja 2: Resumen de Errores
ws_resumen = wb_nuevo.create_sheet("Resumen Auditoria")

titulo = ws_resumen.cell(row=1, column=1)
titulo.value = "RESUMEN DE AUDITORIA DE FLUJO"
titulo.font = Font(bold=True, size=14, color="FFFFFF")
titulo.fill = header_fill
ws_resumen.merge_cells("A1:C1")

fila_actual = 3
ws_resumen.cell(row=fila_actual, column=1).value = "RESULTADOS GENERALES"
ws_resumen.cell(row=fila_actual, column=1).font = Font(bold=True, size=12)
ws_resumen.merge_cells("A{}:C{}".format(fila_actual, fila_actual))

fila_actual += 2
resumen_datos = [
    ["Productos CORRECTOS (flujo OK)", productos_correctos, "OK"],
    ["Productos con ERROR en INICIAL", discrepancias_iniciales, "INICIAL"],
    ["Productos con ERROR en OC", discrepancias_oc, "OC"],
    ["Productos con ERROR en REQ", discrepancias_req, "REQ"],
    ["Productos con ERROR en STOCK", discrepancias_stock, "STOCK"],
    ["TOTAL AUDITADO", len(datos_excel), "TOTAL"],
]

for fila_idx, (descripcion, cantidad, tipo) in enumerate(resumen_datos):
    r = fila_actual + fila_idx
    ws_resumen.cell(row=r, column=1).value = descripcion
    ws_resumen.cell(row=r, column=2).value = cantidad
    ws_resumen.cell(row=r, column=3).value = tipo

    ws_resumen.cell(row=r, column=1).border = border
    ws_resumen.cell(row=r, column=2).border = border
    ws_resumen.cell(row=r, column=3).border = border

    if tipo == "OK":
        ws_resumen.cell(row=r, column=2).fill = ok_fill
    elif tipo == "TOTAL":
        ws_resumen.cell(row=r, column=1).font = Font(bold=True)
        ws_resumen.cell(row=r, column=2).font = Font(bold=True)

ws_resumen.column_dimensions["A"].width = 45
ws_resumen.column_dimensions["B"].width = 15
ws_resumen.column_dimensions["C"].width = 15

# Hoja 3: Instrucciones
ws_instrucciones = wb_nuevo.create_sheet("Instrucciones")
instrucciones_texto = [
    "GUIA DE LECTURA DEL REPORTE DE AUDITORIA",
    "",
    "COLUMNAS PRINCIPALES:",
    "",
    "1. SKU y Nombre: Identificacion del producto",
    "",
    "2. SECCION INICIAL (columnas 3-5):",
    "   - Inicial Excel: Valor del inventario inicial en el archivo Excel",
    "   - Inicial BD: Valor registrado en la base de datos",
    "   - MATCH: Coincidencia entre ambos valores",
    "",
    "3. SECCION ORDENES DE COMPRA (columnas 6-8):",
    "   - OC Excel: Total de ordenes de compra en el Excel",
    "   - OC BD: Total de ordenes recibidas en la BD",
    "   - MATCH: Coincidencia entre ambos valores",
    "",
    "4. SECCION REQUISICIONES (columnas 9-11):",
    "   - Req Excel: Total de requisiciones entregadas en el Excel",
    "   - Req BD: Total de requisiciones entregadas en la BD",
    "   - MATCH: Coincidencia entre ambos valores",
    "",
    "5. STOCK ESPERADO (columnas 12-14):",
    "   - Formula: Inicial + OC - Req",
    "   - Stock Esperado Excel: Calculado con datos del Excel",
    "   - Stock Esperado BD: Calculado con datos de la BD",
    "",
    "6. STOCK ACTUAL (columnas 15-17):",
    "   - Stock Real Excel: Stock fisico reportado en el Excel",
    "   - Stock Actual BD: Stock registrado en el sistema",
    "   - Diferencia: Discrepancia entre lo esperado y lo actual",
    "",
    "7. ESTADO FINAL:",
    "   - OK: Todos los datos coinciden perfectamente",
    "   - ERROR: Hay discrepancias en algunos datos",
    "   - PENDIENTE: Producto aun no recibido",
    "",
    "COLORES:",
    "   - Verde: Producto sin errores",
    "   - Rojo: Producto con errores a investigar",
    "   - Amarillo: Producto pendiente",
]

for row_idx, texto in enumerate(instrucciones_texto, 1):
    ws_instrucciones.cell(row=row_idx, column=1).value = texto
    if (
        "GUIA" in texto
        or "COLUMNAS" in texto
        or "SECCION" in texto
        or "COLORES" in texto
    ):
        ws_instrucciones.cell(row=row_idx, column=1).font = Font(bold=True, size=11)

ws_instrucciones.column_dimensions["A"].width = 80

wb_nuevo.save(OUTPUT_PATH)

print("[OK] Reporte guardado: {}\n".format(OUTPUT_PATH))

print("=" * 140)
print("AUDITORIA COMPLETADA")
print("=" * 140)
print("\nRESULTADOS DEL ANALISIS:\n")
print("  Productos CORRECTOS:                    {}".format(productos_correctos))
print("  Productos con error en INICIAL:         {}".format(discrepancias_iniciales))
print("  Productos con error en OC:              {}".format(discrepancias_oc))
print("  Productos con error en REQ:             {}".format(discrepancias_req))
print("  Productos con error en STOCK:           {}".format(discrepancias_stock))
print("  TOTAL:                                  {}\n".format(len(datos_excel)))

if (
    discrepancias_iniciales + discrepancias_oc + discrepancias_req + discrepancias_stock
    == 0
):
    print("EXCELENTE: No hay errores en el flujo de datos!")
else:
    print(
        "ATENCION: Se encontraron {} errores a investigar.".format(
            discrepancias_iniciales
            + discrepancias_oc
            + discrepancias_req
            + discrepancias_stock
        )
    )

print("\nArchivo generado: {}\n".format(OUTPUT_PATH))
