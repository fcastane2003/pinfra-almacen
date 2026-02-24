#!/usr/bin/env python
# -*- coding: utf-8 -*-

import openpyxl
from decimal import Decimal
from app import app, db
from src.models import (
    Producto,
    OrdenCompraDetalle,
    OrdenCompra,
    RequisicionDetalle,
    Requisicion,
)
from sqlalchemy import func

# Configuración de las 11 órdenes de compra reales
ordenes_compra_reales = [
    "OC-927",
    "OC-926",
    "OC-909",
    "OC-910",
    "OC-908",
    "OC-891",
    "OC-890",
    "OC-894",
    "OC-892",
    "OC-865",
    "OC-859",
]

# Leer datos del Excel
excel_file = "REPORTE_VALIDACION_104_PRODUCTOS_v3.xlsx"
wb = openpyxl.load_workbook(excel_file)
ws = wb.active

# Diccionario para almacenar los datos del Excel
datos_excel = {}

print(f"\n{'='*100}")
print(f"LEYENDO INVENTARIO INICIAL DEL EXCEL ACTUALIZADO")
print(f"{'='*100}\n")

# Saltar encabezados (fila 1)
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    inventario_inicial = ws.cell(row=row_idx, column=3).value

    if sku and nombre:
        inv_inicial = float(inventario_inicial) if inventario_inicial else 0

        datos_excel[sku] = {
            "nombre": nombre,
            "inventario_inicial": inv_inicial,
        }

        print(f"{sku}: Inventario Inicial = {inv_inicial}")

print(f"\n{'='*100}")
print(f"TOTAL PRODUCTOS CARGADOS: {len(datos_excel)}")
print(f"{'='*100}\n")

# Actualizar BD con los datos del Excel
print(f"{'='*100}")
print(f"ACTUALIZANDO BASE DE DATOS CON INVENTARIO INICIAL REAL")
print(f"{'='*100}\n")

with app.app_context():
    actualizados = 0
    no_encontrados = 0

    for sku, datos in sorted(datos_excel.items()):
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            print(f"[!] {sku}: PRODUCTO NO ENCONTRADO EN BD")
            no_encontrados += 1
            continue

        # Guardar Inventario Inicial original
        producto.inventario_inicial = Decimal(str(datos["inventario_inicial"]))
        db.session.add(producto)
        actualizados += 1

        print(
            f"[OK] {sku}: Inventario Inicial actualizado a {datos['inventario_inicial']}"
        )

    db.session.commit()
    print(f"\n[RESUMEN] Productos actualizados: {actualizados}")
    print(f"[RESUMEN] Productos no encontrados: {no_encontrados}\n")

# Generar nuevo reporte con discrepancias
print(f"{'='*100}")
print(f"GENERANDO NUEVO REPORTE CON DISCREPANCIAS ACTUALES")
print(f"{'='*100}\n")

with app.app_context():
    resultados = []

    for sku in sorted(datos_excel.keys()):
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            continue

        # Obtener datos del Excel
        inv_inicial = datos_excel[sku]["inventario_inicial"]

        # Calcular Inventario Recibido desde OC
        # La columna física en la BD es 'numero' pero el modelo usa 'folio'.
        # Ejecutar SQL crudo para sumar usando la columna real 'numero'.
        from sqlalchemy import text

        placeholders = ",".join([f":oc{i}" for i in range(len(ordenes_compra_reales))])
        sql = text(
            f"SELECT SUM(ocd.cantidad) FROM orden_compra_detalles ocd "
            f"JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id "
            f"WHERE ocd.producto_id = :pid AND oc.numero IN ({placeholders})"
        )
        params = {"pid": producto.id}
        for i, val in enumerate(ordenes_compra_reales):
            params[f"oc{i}"] = val

        inv_recibido = db.session.execute(sql, params).scalar()
        inv_recibido = float(inv_recibido) if inv_recibido else 0

        # Calcular Requisiciones Entregadas
        req_entregadas = (
            RequisicionDetalle.query.join(Requisicion)
            .filter(
                RequisicionDetalle.producto_id == producto.id,
                Requisicion.estado == "Entregada",
            )
            .with_entities(func.sum(RequisicionDetalle.cantidad))
            .scalar()
        )
        req_entregadas = float(req_entregadas) if req_entregadas else 0

        # Calcular Stock Esperado
        stock_esperado = inv_inicial + inv_recibido - req_entregadas

        # Stock Real
        stock_real = float(producto.stock_actual) if producto.stock_actual else 0

        # Diferencia
        diferencia = stock_real - stock_esperado

        # Estado
        if diferencia == 0:
            estado = "OK"
        elif abs(diferencia) <= 1:
            estado = "ADVERTENCIA"
        else:
            estado = "ERROR"

        resultado = {
            "sku": sku,
            "nombre": producto.nombre,
            "inv_inicial": inv_inicial,
            "inv_recibido": inv_recibido,
            "req_entregadas": req_entregadas,
            "stock_esperado": stock_esperado,
            "stock_real": stock_real,
            "diferencia": diferencia,
            "estado": estado,
        }

        resultados.append(resultado)

        # Imprimir solo errores y advertencias
        if estado != "OK":
            print(f"{sku} - {producto.nombre}")
            print(
                f"  Inv.Inicial: {inv_inicial}, Inv.Recibido: {inv_recibido}, Req.Entregadas: {req_entregadas}"
            )
            print(f"  Stock Esperado: {stock_esperado}, Stock Real: {stock_real}")
            print(f"  Diferencia: {diferencia} [{estado}]\n")

    # Crear archivo Excel de salida
    print(f"\n{'='*100}")
    print(f"CREANDO ARCHIVO EXCEL CON RESULTADOS")
    print(f"{'='*100}\n")

    # Crear nuevo workbook
    wb_salida = openpyxl.Workbook()
    ws_salida = wb_salida.active
    ws_salida.title = "Discrepancias"

    # Encabezados
    headers = [
        "SKU",
        "Nombre Producto",
        "Inv.Inicial (Real)",
        "Inv.Recibido (OC)",
        "Req.Entregadas",
        "Stock Esperado",
        "Stock Real (BD)",
        "Diferencia",
        "Estado",
    ]

    for col_idx, header in enumerate(headers, 1):
        ws_salida.cell(row=1, column=col_idx, value=header)

    # Agregar datos
    for row_idx, resultado in enumerate(resultados, 2):
        ws_salida.cell(row=row_idx, column=1, value=resultado["sku"])
        ws_salida.cell(row=row_idx, column=2, value=resultado["nombre"])
        ws_salida.cell(row=row_idx, column=3, value=resultado["inv_inicial"])
        ws_salida.cell(row=row_idx, column=4, value=resultado["inv_recibido"])
        ws_salida.cell(row=row_idx, column=5, value=resultado["req_entregadas"])
        ws_salida.cell(row=row_idx, column=6, value=resultado["stock_esperado"])
        ws_salida.cell(row=row_idx, column=7, value=resultado["stock_real"])
        ws_salida.cell(row=row_idx, column=8, value=resultado["diferencia"])
        ws_salida.cell(row=row_idx, column=9, value=resultado["estado"])

    # Ajustar ancho de columnas
    ws_salida.column_dimensions["A"].width = 12
    ws_salida.column_dimensions["B"].width = 40
    ws_salida.column_dimensions["C"].width = 15
    ws_salida.column_dimensions["D"].width = 15
    ws_salida.column_dimensions["E"].width = 15
    ws_salida.column_dimensions["F"].width = 15
    ws_salida.column_dimensions["G"].width = 15
    ws_salida.column_dimensions["H"].width = 15
    ws_salida.column_dimensions["I"].width = 15

    # Guardar archivo
    nombre_salida = "REPORTE_DISCREPANCIAS_DETALLADO.xlsx"
    wb_salida.save(nombre_salida)
    print(f"[OK] Archivo guardado: {nombre_salida}")

    # Mostrar resumen
    ok_count = sum(1 for r in resultados if r["estado"] == "OK")
    adv_count = sum(1 for r in resultados if r["estado"] == "ADVERTENCIA")
    err_count = sum(1 for r in resultados if r["estado"] == "ERROR")

    print(f"\n{'='*100}")
    print(f"RESUMEN FINAL")
    print(f"{'='*100}")
    print(f"[OK] Productos correctos: {ok_count}")
    print(f"[ADVERTENCIA] Productos con advertencia: {adv_count}")
    print(f"[ERROR] Productos con error: {err_count}")
    print(f"TOTAL: {len(resultados)}\n")

print("[COMPLETADO] Proceso finalizado correctamente\n")
