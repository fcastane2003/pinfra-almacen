"""
Script para generar reporte Excel detallado SOLO de productos con discrepancias
Incluye análisis de causa probable, rangos de diferencia y recomendaciones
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


def generar_reporte_errores():
    """Genera reporte Excel detallado solo de productos con discrepancias"""

    app = create_app()

    with app.app_context():
        # Obtener todos los productos
        productos = Producto.query.order_by(Producto.sku).all()

        print(f"\n[*] Analizando {len(productos)} productos...\n")

        # Recolectar datos de productos con discrepancias
        productos_con_error = []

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

            # Stock Real
            stock_real = float(producto.stock_actual)

            # Stock Calculado
            stock_calculado = (
                float(oc_inicial) + float(oc_facturas) - float(req_entregadas)
            )

            # Diferencia
            diferencia = stock_calculado - stock_real
            diferencia_abs = abs(diferencia)

            # Si hay discrepancia, agregar a lista
            if diferencia_abs >= 0.01:
                # Determinar causa probable
                if diferencia > 0:
                    causa = "Stock Real menor que Calculado"
                    recomendacion = "Verificar requisiciones no entregadas o devoluciones no registradas"
                else:
                    causa = "Stock Real mayor que Calculado"
                    recomendacion = (
                        "Verificar entradas no registradas en OC o ajustes manuales"
                    )

                # Categorizar por rango de diferencia
                if diferencia_abs < 10:
                    categoria = "Discrepancia Pequeña (< 10)"
                    prioridad = "BAJA"
                elif diferencia_abs < 100:
                    categoria = "Discrepancia Media (10-100)"
                    prioridad = "MEDIA"
                else:
                    categoria = "Discrepancia Grande (> 100)"
                    prioridad = "ALTA"

                productos_con_error.append(
                    {
                        "sku": producto.sku,
                        "nombre": producto.nombre,
                        "oc_inicial": float(oc_inicial),
                        "oc_facturas": float(oc_facturas),
                        "req_entregadas": float(req_entregadas),
                        "stock_real": stock_real,
                        "stock_calculado": stock_calculado,
                        "diferencia": diferencia,
                        "diferencia_abs": diferencia_abs,
                        "causa": causa,
                        "categoria": categoria,
                        "prioridad": prioridad,
                        "recomendacion": recomendacion,
                    }
                )

        print(
            f"[OK] Se encontraron {len(productos_con_error)} productos con discrepancias\n"
        )

        # Crear workbook
        wb = openpyxl.Workbook()

        # ============================================
        # HOJA 1: DETALLE DE ERRORES
        # ============================================
        ws = wb.active
        ws.title = "Errores Detallado"

        # Definir estilos
        header_fill = PatternFill(
            start_color="C00000", end_color="C00000", fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF", size=11)

        center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
        left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
        number_align = Alignment(horizontal="right", vertical="center")

        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # Colores por prioridad
        prioridad_colors = {
            "ALTA": PatternFill(
                start_color="FF6B6B", end_color="FF6B6B", fill_type="solid"
            ),
            "MEDIA": PatternFill(
                start_color="FFA500", end_color="FFA500", fill_type="solid"
            ),
            "BAJA": PatternFill(
                start_color="FFFF00", end_color="FFFF00", fill_type="solid"
            ),
        }

        prioridad_fonts = {
            "ALTA": Font(color="FFFFFF", bold=True),
            "MEDIA": Font(color="000000", bold=True),
            "BAJA": Font(color="000000", bold=True),
        }

        # Encabezados
        encabezados = [
            "SKU",
            "Nombre",
            "OC-INICIAL",
            "OC/Facturas",
            "Req Entregadas",
            "Stock Real",
            "Stock Calc",
            "Diferencia",
            "Diferencia %",
            "Prioridad",
            "Causa",
            "Recomendación",
        ]

        for col_num, encabezado in enumerate(encabezados, 1):
            celda = ws.cell(row=1, column=col_num)
            celda.value = encabezado
            celda.fill = header_fill
            celda.font = header_font
            celda.alignment = center_align
            celda.border = thin_border

        # Datos ordenados por diferencia (mayor primero)
        productos_ordenados = sorted(
            productos_con_error, key=lambda x: x["diferencia_abs"], reverse=True
        )

        row_num = 2
        for producto in productos_ordenados:
            diferencia_pct = (
                (
                    producto["diferencia_abs"]
                    / max(abs(producto["stock_calculado"]), 1)
                    * 100
                )
                if producto["stock_calculado"] != 0
                else 0
            )

            ws.cell(row=row_num, column=1).value = producto["sku"]
            ws.cell(row=row_num, column=2).value = producto["nombre"]
            ws.cell(row=row_num, column=3).value = producto["oc_inicial"]
            ws.cell(row=row_num, column=4).value = producto["oc_facturas"]
            ws.cell(row=row_num, column=5).value = producto["req_entregadas"]
            ws.cell(row=row_num, column=6).value = producto["stock_real"]
            ws.cell(row=row_num, column=7).value = producto["stock_calculado"]
            ws.cell(row=row_num, column=8).value = producto["diferencia"]
            ws.cell(row=row_num, column=9).value = diferencia_pct / 100
            ws.cell(row=row_num, column=10).value = producto["prioridad"]
            ws.cell(row=row_num, column=11).value = producto["causa"]
            ws.cell(row=row_num, column=12).value = producto["recomendacion"]

            # Aplicar bordes y formato
            for col in range(1, len(encabezados) + 1):
                celda = ws.cell(row=row_num, column=col)
                celda.border = thin_border

                if col == 2:
                    celda.alignment = left_align
                elif col == 11:
                    celda.alignment = left_align
                elif col == 12:
                    celda.alignment = left_align
                elif col == 10:
                    celda.alignment = center_align
                else:
                    celda.alignment = number_align

                # Formato de números
                if col in [3, 4, 5, 6, 7, 8]:
                    celda.number_format = "0.00"
                elif col == 9:
                    celda.number_format = "0.00%"

                # Colorear prioridad
                if col == 10:
                    celda.fill = prioridad_colors.get(
                        producto["prioridad"], PatternFill()
                    )
                    celda.font = prioridad_fonts.get(producto["prioridad"], Font())

            row_num += 1

        # Ajustar anchos
        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 35
        ws.column_dimensions["C"].width = 12
        ws.column_dimensions["D"].width = 12
        ws.column_dimensions["E"].width = 14
        ws.column_dimensions["F"].width = 12
        ws.column_dimensions["G"].width = 12
        ws.column_dimensions["H"].width = 13
        ws.column_dimensions["I"].width = 13
        ws.column_dimensions["J"].width = 11
        ws.column_dimensions["K"].width = 30
        ws.column_dimensions["L"].width = 40

        ws.freeze_panes = "A2"

        # ============================================
        # HOJA 2: RESUMEN ANALÍTICO
        # ============================================
        ws_resumen = wb.create_sheet("Resumen Errores")

        # Contar por prioridad
        alta = len([p for p in productos_con_error if p["prioridad"] == "ALTA"])
        media = len([p for p in productos_con_error if p["prioridad"] == "MEDIA"])
        baja = len([p for p in productos_con_error if p["prioridad"] == "BAJA"])

        # Estadísticas
        diferencia_total = sum([abs(p["diferencia"]) for p in productos_con_error])
        diferencia_promedio = (
            diferencia_total / len(productos_con_error) if productos_con_error else 0
        )
        diferencia_maxima = (
            max([p["diferencia_abs"] for p in productos_con_error])
            if productos_con_error
            else 0
        )
        diferencia_minima = (
            min([p["diferencia_abs"] for p in productos_con_error])
            if productos_con_error
            else 0
        )

        # Mayor discrepancia
        mayor = (
            max(productos_con_error, key=lambda x: x["diferencia_abs"])
            if productos_con_error
            else None
        )

        row = 1

        # Título
        ws_resumen[f"A{row}"] = "RESUMEN DE DISCREPANCIAS"
        ws_resumen[f"A{row}"].font = Font(bold=True, size=14, color="FFFFFF")
        ws_resumen[f"A{row}"].fill = PatternFill(
            start_color="C00000", end_color="C00000", fill_type="solid"
        )
        ws_resumen.merge_cells(f"A{row}:D{row}")
        row += 2

        # Estadísticas generales
        ws_resumen[f"A{row}"] = "ESTADÍSTICAS GENERALES"
        ws_resumen[f"A{row}"].font = Font(bold=True, size=12, color="FFFFFF")
        ws_resumen[f"A{row}"].fill = PatternFill(
            start_color="595959", end_color="595959", fill_type="solid"
        )
        ws_resumen.merge_cells(f"A{row}:D{row}")
        row += 1

        ws_resumen[f"A{row}"] = "Total de productos con discrepancias:"
        ws_resumen[f"B{row}"] = len(productos_con_error)
        ws_resumen[f"B{row}"].font = Font(bold=True, size=12)
        row += 1

        ws_resumen[f"A{row}"] = "Diferencia Total Acumulada:"
        ws_resumen[f"B{row}"] = diferencia_total
        ws_resumen[f"B{row}"].number_format = "0.00"
        row += 1

        ws_resumen[f"A{row}"] = "Diferencia Promedio:"
        ws_resumen[f"B{row}"] = diferencia_promedio
        ws_resumen[f"B{row}"].number_format = "0.00"
        row += 1

        ws_resumen[f"A{row}"] = "Diferencia Máxima:"
        ws_resumen[f"B{row}"] = diferencia_maxima
        ws_resumen[f"B{row}"].number_format = "0.00"
        row += 1

        ws_resumen[f"A{row}"] = "Diferencia Mínima:"
        ws_resumen[f"B{row}"] = diferencia_minima
        ws_resumen[f"B{row}"].number_format = "0.00"
        row += 2

        # Por prioridad
        ws_resumen[f"A{row}"] = "DISTRIBUCIÓN POR PRIORIDAD"
        ws_resumen[f"A{row}"].font = Font(bold=True, size=12, color="FFFFFF")
        ws_resumen[f"A{row}"].fill = PatternFill(
            start_color="595959", end_color="595959", fill_type="solid"
        )
        ws_resumen.merge_cells(f"A{row}:D{row}")
        row += 1

        ws_resumen[f"A{row}"] = "ALTA (Diferencia > 100):"
        ws_resumen[f"B{row}"] = alta
        ws_resumen[f"B{row}"].fill = prioridad_colors["ALTA"]
        ws_resumen[f"B{row}"].font = Font(bold=True, color="FFFFFF")
        row += 1

        ws_resumen[f"A{row}"] = "MEDIA (10-100):"
        ws_resumen[f"B{row}"] = media
        ws_resumen[f"B{row}"].fill = prioridad_colors["MEDIA"]
        ws_resumen[f"B{row}"].font = prioridad_fonts["MEDIA"]
        row += 1

        ws_resumen[f"A{row}"] = "BAJA (< 10):"
        ws_resumen[f"B{row}"] = baja
        ws_resumen[f"B{row}"].fill = prioridad_colors["BAJA"]
        ws_resumen[f"B{row}"].font = prioridad_fonts["BAJA"]
        row += 2

        # Producto con mayor discrepancia
        if mayor:
            ws_resumen[f"A{row}"] = "PRODUCTO CON MAYOR DISCREPANCIA"
            ws_resumen[f"A{row}"].font = Font(bold=True, size=12, color="FFFFFF")
            ws_resumen[f"A{row}"].fill = PatternFill(
                start_color="595959", end_color="595959", fill_type="solid"
            )
            ws_resumen.merge_cells(f"A{row}:D{row}")
            row += 1

            ws_resumen[f"A{row}"] = "SKU:"
            ws_resumen[f"B{row}"] = mayor["sku"]
            ws_resumen[f"B{row}"].font = Font(bold=True)
            row += 1

            ws_resumen[f"A{row}"] = "Nombre:"
            ws_resumen[f"B{row}"] = mayor["nombre"]
            row += 1

            ws_resumen[f"A{row}"] = "Diferencia:"
            ws_resumen[f"B{row}"] = mayor["diferencia_abs"]
            ws_resumen[f"B{row}"].number_format = "0.00"
            row += 1

            ws_resumen[f"A{row}"] = "Stock Real vs Calculado:"
            ws_resumen[f"B{row}"] = (
                f"{mayor['stock_real']:.2f} vs {mayor['stock_calculado']:.2f}"
            )
            row += 1

            ws_resumen[f"A{row}"] = "Causa:"
            ws_resumen[f"B{row}"] = mayor["causa"]
            row += 1

            ws_resumen[f"A{row}"] = "Recomendación:"
            ws_resumen[f"B{row}"] = mayor["recomendacion"]
            row += 1

        # Ajustar columnas
        ws_resumen.column_dimensions["A"].width = 35
        ws_resumen.column_dimensions["B"].width = 30
        ws_resumen.column_dimensions["C"].width = 20
        ws_resumen.column_dimensions["D"].width = 20

        # Guardar
        nombre_archivo = (
            f"REPORTE_ERRORES_DETALLADO_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        wb.save(nombre_archivo)

        print("=" * 120)
        print("REPORTE DE DISCREPANCIAS GENERADO EXITOSAMENTE")
        print("=" * 120)
        print(f"\nArchivo: {nombre_archivo}")
        print(f"\nRESULTADOS:")
        print(f"  Total de productos con discrepancias: {len(productos_con_error)}")
        print(f"  - Prioridad ALTA (> 100 unidades): {alta}")
        print(f"  - Prioridad MEDIA (10-100 unidades): {media}")
        print(f"  - Prioridad BAJA (< 10 unidades): {baja}")
        print(f"\nESTADÍSTICAS:")
        print(f"  Diferencia Total Acumulada: {diferencia_total:.2f} unidades")
        print(f"  Diferencia Promedio: {diferencia_promedio:.2f} unidades")
        print(f"  Diferencia Máxima: {diferencia_maxima:.2f} unidades")
        print(f"  Diferencia Mínima: {diferencia_minima:.2f} unidades")
        if mayor:
            print(f"\nPRODUCTO CON MAYOR DISCREPANCIA:")
            print(f"  SKU: {mayor['sku']}")
            print(f"  Nombre: {mayor['nombre']}")
            print(f"  Diferencia: {mayor['diferencia_abs']:.2f} unidades")
            print(f"  Causa: {mayor['causa']}")
        print("\n" + "=" * 120 + "\n")


if __name__ == "__main__":
    generar_reporte_errores()
