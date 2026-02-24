"""
Script para generar reporte Excel con 104 productos validados
Columnas: SKU, Nombre, OC-INICIAL, OC/Facturas, Requisiciones Entregadas, Stock Real, Stock Calculado, Diferencia
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from app import db, create_app
from src.models.inventario import Producto
from src.models.compras import OrdenCompraDetalle
from src.models.requisiciones import RequisicionDetalle
from sqlalchemy import func


def generar_reporte_validacion():
    """Genera reporte Excel con validación de cifras para 104 productos"""

    app = create_app()

    with app.app_context():
        # Obtener todos los productos
        productos = Producto.query.order_by(Producto.sku).all()

        print(f"\n[*] Procesando {len(productos)} productos...")

        # Crear workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Validacion Inventario"

        # Definir estilos
        header_fill = PatternFill(
            start_color="366092", end_color="366092", fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF", size=11)

        center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
        number_align = Alignment(horizontal="right", vertical="center")

        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # Colores para validación
        correcto_fill = PatternFill(
            start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"
        )
        correcto_font = Font(color="006100", bold=True)

        error_fill = PatternFill(
            start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
        )
        error_font = Font(color="9C0006", bold=True)

        # Encabezados
        encabezados = [
            "SKU",
            "Nombre",
            "OC-INICIAL",
            "OC/Facturas",
            "Requisiciones Entregadas",
            "Stock Real",
            "Stock Calculado",
            "Diferencia",
            "Estado",
        ]

        for col_num, encabezado in enumerate(encabezados, 1):
            celda = ws.cell(row=1, column=col_num)
            celda.value = encabezado
            celda.fill = header_fill
            celda.font = header_font
            celda.alignment = center_align
            celda.border = thin_border

        # Datos
        row_num = 2
        productos_correctos = 0
        productos_discrepancias = 0

        print(f"[*] Leyendo datos de la BD...\n")

        for producto in productos:
            # OC-INICIAL (ID=10)
            oc_inicial = (
                db.session.query(func.sum(OrdenCompraDetalle.cantidad))
                .filter(
                    OrdenCompraDetalle.producto_id == producto.id,
                    OrdenCompraDetalle.orden_compra_id == 10,
                )
                .scalar()
                or 0
            )

            # OC/FACTURAS (ID!=10)
            oc_facturas = (
                db.session.query(func.sum(OrdenCompraDetalle.cantidad))
                .filter(
                    OrdenCompraDetalle.producto_id == producto.id,
                    OrdenCompraDetalle.orden_compra_id != 10,
                )
                .scalar()
                or 0
            )

            # REQUISICIONES ENTREGADAS
            req_entregadas = (
                db.session.query(func.sum(RequisicionDetalle.cantidad_entregada))
                .filter(RequisicionDetalle.producto_id == producto.id)
                .scalar()
                or 0
            )

            # Stock Real (actual en BD)
            stock_real = float(producto.stock_actual)

            # Stock Calculado
            stock_calculado = (
                float(oc_inicial) + float(oc_facturas) - float(req_entregadas)
            )

            # Diferencia
            diferencia = abs(stock_calculado - stock_real)

            # Estado
            estado = "CORRECTO" if diferencia < 0.01 else "ERROR"

            # Escribir fila
            ws.cell(row=row_num, column=1).value = producto.sku
            ws.cell(row=row_num, column=2).value = producto.nombre
            ws.cell(row=row_num, column=3).value = float(oc_inicial)
            ws.cell(row=row_num, column=4).value = float(oc_facturas)
            ws.cell(row=row_num, column=5).value = float(req_entregadas)
            ws.cell(row=row_num, column=6).value = stock_real
            ws.cell(row=row_num, column=7).value = stock_calculado
            ws.cell(row=row_num, column=8).value = diferencia
            ws.cell(row=row_num, column=9).value = estado

            # Aplicar bordes
            for col in range(1, len(encabezados) + 1):
                celda = ws.cell(row=row_num, column=col)
                celda.border = thin_border

                # Alineación
                if col == 2:
                    celda.alignment = Alignment(horizontal="left", vertical="center")
                elif col == 9:
                    celda.alignment = center_align
                else:
                    celda.alignment = number_align

                # Formato de números
                if col in [3, 4, 5, 6, 7, 8]:
                    celda.number_format = "0.00"

            # Colorear según validación
            if estado == "CORRECTO":
                productos_correctos += 1
                ws.cell(row=row_num, column=9).fill = correcto_fill
                ws.cell(row=row_num, column=9).font = correcto_font
            else:
                productos_discrepancias += 1
                ws.cell(row=row_num, column=9).fill = error_fill
                ws.cell(row=row_num, column=9).font = error_font

            row_num += 1

        # Ajustar anchos de columna
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 40
        ws.column_dimensions["C"].width = 13
        ws.column_dimensions["D"].width = 13
        ws.column_dimensions["E"].width = 18
        ws.column_dimensions["F"].width = 13
        ws.column_dimensions["G"].width = 17
        ws.column_dimensions["H"].width = 13
        ws.column_dimensions["I"].width = 12

        # Congelar primera fila
        ws.freeze_panes = "A2"

        # Agregar hoja de resumen
        ws_resumen = wb.create_sheet("Resumen")

        ws_resumen["A1"] = "RESUMEN DE VALIDACIÓN"
        ws_resumen["A1"].font = Font(bold=True, size=14)

        ws_resumen["A3"] = "Total de Productos:"
        ws_resumen["B3"] = len(productos)

        ws_resumen["A4"] = "Productos Correctos:"
        ws_resumen["B4"] = productos_correctos
        ws_resumen["B4"].fill = correcto_fill
        ws_resumen["B4"].font = correcto_font

        ws_resumen["A5"] = "Productos con Discrepancias:"
        ws_resumen["B5"] = productos_discrepancias
        if productos_discrepancias > 0:
            ws_resumen["B5"].fill = error_fill
            ws_resumen["B5"].font = error_font

        ws_resumen["A6"] = "Porcentaje Correcto:"
        porcentaje = (
            (productos_correctos / len(productos) * 100) if len(productos) > 0 else 0
        )
        ws_resumen["B6"] = f"{porcentaje:.2f}%"
        ws_resumen["B6"].number_format = '0.00"%"'

        ws_resumen["A8"] = f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        for col in ["A", "B"]:
            ws_resumen.column_dimensions[col].width = 30

        # Guardar
        nombre_archivo = f"REPORTE_VALIDACION_104_PRODUCTOS_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        wb.save(nombre_archivo)

        print("=" * 100)
        print("REPORTE GENERADO EXITOSAMENTE")
        print("=" * 100)
        print(f"\nArchivo: {nombre_archivo}")
        print(f"\nResultados:")
        print(f"  Total de productos: {len(productos)}")
        print(f"  Correctos: {productos_correctos}")
        print(f"  Con discrepancias: {productos_discrepancias}")
        print(f"  Porcentaje correcto: {porcentaje:.2f}%")
        print("\n" + "=" * 100 + "\n")


if __name__ == "__main__":
    generar_reporte_validacion()
