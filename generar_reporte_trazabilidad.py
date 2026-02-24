#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Generador de Reporte de Trazabilidad de Inventario en Excel
"""

import sqlite3
from datetime import datetime
import os

try:
    import pandas as pd
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils.dataframe import dataframe_to_rows
except ImportError:
    print("Instalando dependencias necesarias...")
    import subprocess

    subprocess.check_call(["pip", "install", "pandas", "openpyxl"])
    import pandas as pd
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
    from openpyxl.utils.dataframe import dataframe_to_rows

DB_PATH = "instance/almacen_pinfra.db"


def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def obtener_datos_productos(conn):
    """Obtener todos los datos de trazabilidad por producto."""
    cursor = conn.cursor()

    # Obtener todos los productos activos
    cursor.execute(
        """
        SELECT id, sku, nombre, stock_actual
        FROM productos
        WHERE activo = 1
        ORDER BY sku
    """
    )
    productos = cursor.fetchall()

    datos = []

    for prod in productos:
        prod_id = prod["id"]
        sku = prod["sku"]
        nombre = prod["nombre"]
        stock_actual = prod["stock_actual"] or 0

        # Inventario Inicial (de lotes INICIAL-*)
        cursor.execute(
            """
            SELECT COALESCE(SUM(cantidad_inicial), 0) as total
            FROM lotes
            WHERE producto_id = ? AND (codigo_lote LIKE 'INICIAL-%' OR codigo_lote LIKE 'LOTE-INICIAL-%')
        """,
            (prod_id,),
        )
        inv_inicial = cursor.fetchone()["total"] or 0

        # Ordenes de Compra (cantidades)
        cursor.execute(
            """
            SELECT 
                GROUP_CONCAT(DISTINCT oc.numero) as ordenes,
                COALESCE(SUM(ocd.cantidad), 0) as total_cantidad
            FROM ordenes_compra_detalle ocd
            JOIN ordenes_compra oc ON ocd.orden_compra_id = oc.id
            WHERE ocd.producto_id = ?
        """,
            (prod_id,),
        )
        oc_result = cursor.fetchone()
        ordenes_compra = oc_result["ordenes"] or ""
        cantidad_oc = oc_result["total_cantidad"] or 0

        # Facturas (cantidades recibidas)
        cursor.execute(
            """
            SELECT 
                GROUP_CONCAT(DISTINCT f.numero_factura) as facturas,
                COALESCE(SUM(fd.cantidad), 0) as total_cantidad
            FROM facturas_detalle fd
            JOIN facturas f ON fd.factura_id = f.id
            WHERE fd.producto_id = ? AND f.estado = 'Completada'
        """,
            (prod_id,),
        )
        fac_result = cursor.fetchone()
        facturas = fac_result["facturas"] or ""
        cantidad_factura = fac_result["total_cantidad"] or 0

        # Requisiciones Entregadas
        cursor.execute(
            """
            SELECT 
                COUNT(DISTINCT r.id) as num_requisiciones,
                COALESCE(SUM(rd.cantidad_entregada), 0) as total_entregado
            FROM requisiciones_detalle rd
            JOIN requisiciones r ON rd.requisicion_id = r.id
            WHERE rd.producto_id = ? 
            AND r.estado IN ('Entregada', 'entregada', 'ENTREGADA', 'Recibida', 'recibida')
        """,
            (prod_id,),
        )
        req_result = cursor.fetchone()
        num_requisiciones = req_result["num_requisiciones"] or 0
        cantidad_entregada = req_result["total_entregado"] or 0

        # Calcular balance
        # Inventario Final = Inicial + Compras (Facturas) - Entregas
        inv_calculado = inv_inicial + cantidad_factura - cantidad_entregada

        datos.append(
            {
                "SKU": sku,
                "Nombre": nombre,
                "Inv. Inicial": inv_inicial,
                "Cant. OC": cantidad_oc,
                "Órdenes de Compra": ordenes_compra,
                "Cant. Facturada": cantidad_factura,
                "Facturas": facturas,
                "Req. Entregadas": num_requisiciones,
                "Cant. Entregada": cantidad_entregada,
                "Inv. Calculado": inv_calculado,
                "Inv. Sistema": stock_actual,
                "Diferencia": stock_actual - inv_calculado,
            }
        )

    return datos


def crear_excel(datos, filename):
    """Crear archivo Excel con formato profesional."""

    # Crear DataFrame
    df = pd.DataFrame(datos)

    # Crear workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Trazabilidad Inventario"

    # Estilos
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(
        start_color="4472C4", end_color="4472C4", fill_type="solid"
    )
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    cell_alignment = Alignment(horizontal="left", vertical="center")
    number_alignment = Alignment(horizontal="right", vertical="center")

    thin_border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Título
    ws.merge_cells("A1:L1")
    ws["A1"] = (
        f"REPORTE DE TRAZABILIDAD DE INVENTARIO - {datetime.now().strftime('%d/%m/%Y %H:%M')}"
    )
    ws["A1"].font = Font(bold=True, size=14)
    ws["A1"].alignment = Alignment(horizontal="center")

    # Headers en fila 3
    headers = list(df.columns)
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=3, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # Datos
    for row_idx, row_data in enumerate(datos, 4):
        for col_idx, header in enumerate(headers, 1):
            value = row_data[header]
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.border = thin_border

            # Formato según tipo de columna
            if header in ["SKU", "Nombre", "Órdenes de Compra", "Facturas"]:
                cell.alignment = cell_alignment
            else:
                cell.alignment = number_alignment

            # Resaltar diferencias
            if header == "Diferencia" and value != 0:
                cell.font = Font(bold=True, color="FF0000")

    # Ajustar anchos de columna
    column_widths = {
        "A": 12,  # SKU
        "B": 40,  # Nombre
        "C": 12,  # Inv. Inicial
        "D": 10,  # Cant. OC
        "E": 30,  # Órdenes de Compra
        "F": 14,  # Cant. Facturada
        "G": 40,  # Facturas
        "H": 14,  # Req. Entregadas
        "I": 14,  # Cant. Entregada
        "J": 14,  # Inv. Calculado
        "K": 12,  # Inv. Sistema
        "L": 12,  # Diferencia
    }

    for col, width in column_widths.items():
        ws.column_dimensions[col].width = width

    # Fila de totales
    total_row = len(datos) + 4
    ws.cell(row=total_row, column=1, value="TOTALES").font = Font(bold=True)

    # Sumar columnas numéricas
    numeric_cols = ["C", "D", "F", "H", "I", "J", "K", "L"]
    col_indices = {"C": 2, "D": 3, "F": 5, "H": 7, "I": 8, "J": 9, "K": 10, "L": 11}

    for col_letter, col_idx in col_indices.items():
        total = sum(
            d[headers[col_idx]]
            for d in datos
            if isinstance(d[headers[col_idx]], (int, float))
        )
        cell = ws.cell(row=total_row, column=col_idx + 1, value=total)
        cell.font = Font(bold=True)
        cell.border = thin_border
        cell.alignment = number_alignment

    # Guardar
    wb.save(filename)
    return filename


def main():
    print("=" * 80)
    print("GENERANDO REPORTE DE TRAZABILIDAD EN EXCEL")
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

    conn = conectar()

    print("\n[1/3] Obteniendo datos de productos...")
    datos = obtener_datos_productos(conn)
    print(f"      Se encontraron {len(datos)} productos")

    conn.close()

    print("\n[2/3] Generando archivo Excel...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"Reporte_Trazabilidad_Inventario_{timestamp}.xlsx"

    crear_excel(datos, filename)

    print(f"\n[3/3] Archivo generado exitosamente:")
    print(f"      📊 {os.path.abspath(filename)}")

    # Mostrar resumen
    print("\n" + "=" * 80)
    print("RESUMEN DEL REPORTE")
    print("=" * 80)

    total_inicial = sum(d["Inv. Inicial"] for d in datos)
    total_facturado = sum(d["Cant. Facturada"] for d in datos)
    total_entregado = sum(d["Cant. Entregada"] for d in datos)
    total_sistema = sum(d["Inv. Sistema"] for d in datos)

    print(f"  Total Inventario Inicial:    {total_inicial:,.0f}")
    print(f"  Total Facturado (Compras):   {total_facturado:,.0f}")
    print(f"  Total Entregado (Salidas):   {total_entregado:,.0f}")
    print(f"  Total Inventario Sistema:    {total_sistema:,.0f}")

    # Productos con diferencias
    con_diferencia = [d for d in datos if d["Diferencia"] != 0]
    if con_diferencia:
        print(f"\n  ⚠️  Productos con diferencia: {len(con_diferencia)}")
    else:
        print(f"\n  ✅ Todos los productos cuadran")

    print("\n" + "=" * 80)
    print("REPORTE COMPLETADO")
    print("=" * 80)

    return filename


if __name__ == "__main__":
    filename = main()
