#!/usr/bin/env python
"""
Script para generar reporte con OC-INICIAL y OC/FACTURAS separadas
"""
import sys

sys.path.insert(0, "/home/user/app")

from app import db, create_app
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from sqlalchemy import func

app = create_app()

with app.app_context():
    print("[*] GENERANDO REPORTE CON OC SEPARADAS...")

    productos = Producto.query.all()
    wb = Workbook()
    ws = wb.active
    ws.title = "Inventario"

    # Estilos
    header_fill = PatternFill(
        start_color="4472C4", end_color="4472C4", fill_type="solid"
    )
    header_font = Font(bold=True, color="FFFFFF", size=12)
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Encabezados
    headers = [
        "SKU",
        "Nombre",
        "OC-INICIAL",
        "OC/Facturas",
        "Requisiciones Entregadas",
        "Stock Real",
    ]
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border

    # Ancho de columnas
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 40
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 15
    ws.column_dimensions["E"].width = 20
    ws.column_dimensions["F"].width = 12

    # Llenar datos
    row = 2
    for producto in productos:
        sku = producto.sku
        nombre = producto.nombre

        # OC-INICIAL: Solo orden con ID 10
        oc_inicial_total = (
            db.session.query(func.sum(OrdenCompraDetalle.cantidad))
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompraDetalle.orden_compra_id == 10,
            )
            .scalar()
        )
        oc_inicial = oc_inicial_total if oc_inicial_total else 0

        # OC/Facturas: Órdenes diferentes a 10
        total_oc_facturas = (
            db.session.query(func.sum(OrdenCompraDetalle.cantidad))
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompraDetalle.orden_compra_id != 10,
            )
            .scalar()
        )
        total_oc_cifra = total_oc_facturas if total_oc_facturas else 0

        # Requisiciones Entregadas
        total_req_entregada = (
            db.session.query(func.sum(RequisicionDetalle.cantidad_entregada))
            .join(Requisicion, Requisicion.id == RequisicionDetalle.requisicion_id)
            .filter(
                RequisicionDetalle.producto_id == producto.id,
                Requisicion.estado == "Entregada",
                RequisicionDetalle.cantidad_entregada > 0,
            )
            .scalar()
        )
        total_req_entregada_cifra = total_req_entregada if total_req_entregada else 0

        # Stock Real
        stock_real = producto.stock_actual

        # Escribir fila
        ws.cell(row=row, column=1).value = sku
        ws.cell(row=row, column=2).value = nombre
        ws.cell(row=row, column=3).value = oc_inicial
        ws.cell(row=row, column=4).value = total_oc_cifra
        ws.cell(row=row, column=5).value = total_req_entregada_cifra
        ws.cell(row=row, column=6).value = stock_real

        # Aplicar estilos
        for col in range(1, 7):
            cell = ws.cell(row=row, column=col)
            cell.border = border
            cell.alignment = Alignment(horizontal="center", vertical="center")
            if col > 2:
                cell.number_format = "0"

        row += 1

    # Guardar
    output_file = "reporte_inventario_separado.xlsx"
    wb.save(output_file)
    print(f"[OK] Reporte guardado en {output_file}")
    print(f"[OK] Total productos: {len(productos)}")
