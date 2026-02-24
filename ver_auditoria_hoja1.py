#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Lector de Reporte de Auditoria - Hoja 1
Muestra los detalles de todos los productos con sus discrepancias
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import openpyxl
from datetime import datetime

# Buscar el archivo mas reciente
import glob

archivos = glob.glob("AUDITORIA_FLUJO_COMPLETO_*.xlsx")
if not archivos:
    print("[ERROR] No se encontro reporte de auditoria")
    sys.exit(1)

archivo_reporte = max(archivos, key=os.path.getctime)
print("\n[OK] Leyendo: {}\n".format(archivo_reporte))

wb = openpyxl.load_workbook(archivo_reporte)
ws = wb["Auditoria Completa"]

print("=" * 180)
print("AUDITORIA - DETALLE DE PRODUCTOS")
print("=" * 180)
print("\nFormato: [ESTADO] SKU | Nombre Producto")
print(
    "          INICIAL: Excel={} vs BD={} | OC: Excel={} vs BD={} | REQ: Excel={} vs BD={}"
)
print("          ESPERADO: {} vs ACTUAL: {} (Diferencia: {})")
print("\n" + "=" * 180 + "\n")

productos_ok = 0
productos_error = 0
productos_pendiente = 0

datos_por_estado = {"OK": [], "ERROR": [], "PENDIENTE": []}

# Leer datos (empezando en fila 2, saltando header)
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value

    inicial_excel = ws.cell(row=row_idx, column=3).value
    inicial_bd = ws.cell(row=row_idx, column=4).value
    inicial_match = ws.cell(row=row_idx, column=5).value

    oc_excel = ws.cell(row=row_idx, column=6).value
    oc_bd = ws.cell(row=row_idx, column=7).value
    oc_match = ws.cell(row=row_idx, column=8).value

    req_excel = ws.cell(row=row_idx, column=9).value
    req_bd = ws.cell(row=row_idx, column=10).value
    req_match = ws.cell(row=row_idx, column=11).value

    stock_esperado_excel = ws.cell(row=row_idx, column=12).value
    stock_esperado_bd = ws.cell(row=row_idx, column=13).value
    stock_match = ws.cell(row=row_idx, column=14).value

    stock_real_excel = ws.cell(row=row_idx, column=15).value
    stock_actual_bd = ws.cell(row=row_idx, column=16).value
    diferencia = ws.cell(row=row_idx, column=17).value

    estado = ws.cell(row=row_idx, column=18).value
    errores = ws.cell(row=row_idx, column=19).value

    if not sku:
        break

    # Contar por estado
    if estado == "OK":
        productos_ok += 1
        estado_display = "[OK]"
    elif estado == "PENDIENTE":
        productos_pendiente += 1
        estado_display = "[PENDIENTE]"
    else:
        productos_error += 1
        estado_display = "[ERROR]"

    # Preparar datos para mostrar
    linea1 = "{} {} | {}".format(estado_display, sku, nombre)

    linea2 = "  INICIAL: Excel={} vs BD={} ({})".format(
        inicial_excel, inicial_bd, inicial_match
    )

    linea3 = "  OC:      Excel={} vs BD={} ({})".format(oc_excel, oc_bd, oc_match)

    linea4 = "  REQ:     Excel={} vs BD={} ({})".format(req_excel, req_bd, req_match)

    linea5 = "  STOCK ESPERADO: Excel={} vs BD={} ({})".format(
        stock_esperado_excel, stock_esperado_bd, stock_match
    )

    linea6 = "  STOCK ACTUAL:   Excel={} vs BD={} (Diferencia: {})".format(
        stock_real_excel, stock_actual_bd, diferencia
    )

    linea7 = "  ERRORES: {}".format(errores)

    dato_completo = "\n".join([linea1, linea2, linea3, linea4, linea5, linea6, linea7])
    datos_por_estado[estado].append(dato_completo)

# Mostrar primero los PENDIENTE
if datos_por_estado["PENDIENTE"]:
    print("\n[PENDIENTE] - Productos sin recibir (4 productos)")
    print("-" * 180)
    for dato in datos_por_estado["PENDIENTE"]:
        print(dato)
        print()

# Mostrar los OK
if datos_por_estado["OK"]:
    print("\n[OK] - Productos sin errores (29 productos)")
    print("-" * 180)
    for dato in datos_por_estado["OK"][:10]:  # Mostrar primeros 10
        print(dato)
        print()
    if len(datos_por_estado["OK"]) > 10:
        print(
            "... y {} productos mas OK (no mostrados)".format(
                len(datos_por_estado["OK"]) - 10
            )
        )
        print()

# Mostrar los ERROR
if datos_por_estado["ERROR"]:
    print("\n[ERROR] - Productos con discrepancias (71 productos)")
    print("-" * 180)
    print("\nMostrando primeros 20 productos con error:\n")
    for idx, dato in enumerate(datos_por_estado["ERROR"][:20], 1):
        print(dato)
        print()

    if len(datos_por_estado["ERROR"]) > 20:
        print(
            "... y {} productos mas con ERROR".format(
                len(datos_por_estado["ERROR"]) - 20
            )
        )
        print(
            "\nPara ver todos los detalles, abre el archivo: {}".format(archivo_reporte)
        )

print("\n" + "=" * 180)
print("RESUMEN EJECUTIVO")
print("=" * 180)
print("\n  Productos CORRECTOS:        {}".format(productos_ok))
print("  Productos CON ERROR:        {}".format(productos_error))
print("  Productos PENDIENTE:        {}".format(productos_pendiente))
print(
    "  TOTAL:                      {}\n".format(
        productos_ok + productos_error + productos_pendiente
    )
)

print("RECOMENDACIONES:")
print(
    "\n1. Revisar por que las Ordenes de Compra NO se estan registrando en BD (58 productos)"
)
print(
    "2. Revisar por que las Requisiciones NO se estan registrando en BD (59 productos)"
)
print(
    "3. Verificar que los movimientos de inventario esten siendo procesados correctamente"
)
print("\n" + "=" * 180 + "\n")
