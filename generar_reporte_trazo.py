#!/usr/bin/env python
"""
Script para generar reporte de trazo de productos en Excel
Incluye: SKU, Nombre, Stock Real, OC/Facturas, Requisiciones Entregadas
"""

from app import db, create_app
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

app = create_app()

with app.app_context():
    print("[*] GENERANDO REPORTE DE TRAZO DE PRODUCTOS...")

    # Obtener todos los productos
    productos = Producto.query.all()

    # Crear workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Trazo Productos"

    # Configurar estilos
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
    headers = ["SKU", "Nombre", "Stock Real", "OC/Facturas", "Requisiciones Entregadas"]
    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.value = header
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border

    # Ancho de columnas
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 35
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 20
    ws.column_dimensions["E"].width = 25

    # Llenar datos
    row = 2
    for producto in productos:
        # SKU y Nombre
        sku = producto.sku
        nombre = producto.nombre
        stock_real = producto.stock_actual

        # Contar OC/Facturas (ordenes de compra por detalle)
        oc_count = OrdenCompraDetalle.query.filter_by(producto_id=producto.id).count()
        ocs = f"{oc_count} OC" if oc_count > 0 else "Sin OC"

        # Contar Requisiciones Entregadas
        req_entregadas = (
            db.session.query(RequisicionDetalle)
            .join(Requisicion, Requisicion.id == RequisicionDetalle.requisicion_id)
            .filter(
                RequisicionDetalle.producto_id == producto.id,
                Requisicion.estado == "Entregada",
            )
            .count()
        )

        # Total requisiciones (independiente del estado)
        total_req = (
            db.session.query(RequisicionDetalle)
            .filter(RequisicionDetalle.producto_id == producto.id)
            .count()
        )

        req_info = (
            f"{req_entregadas}/{total_req} Entregadas"
            if total_req > 0
            else "Sin requisiciones"
        )

        # Escribir fila
        ws.cell(row=row, column=1).value = sku
        ws.cell(row=row, column=2).value = nombre
        ws.cell(row=row, column=3).value = stock_real
        ws.cell(row=row, column=4).value = ocs
        ws.cell(row=row, column=5).value = req_info

        # Aplicar estilos
        for col in range(1, 6):
            cell = ws.cell(row=row, column=col)
            cell.border = border
            cell.alignment = Alignment(horizontal="left", vertical="center")
            if col == 3:
                cell.alignment = Alignment(horizontal="center", vertical="center")

        row += 1

    # Guardar archivo
    output_file = "reporte_trazo_productos.xlsx"
    wb.save(output_file)

    print(f"\n[SUCCESS] Reporte generado exitosamente!")
    print(f"[OK] Archivo: {output_file}")
    print(f"[OK] Total de productos: {len(productos)}")
