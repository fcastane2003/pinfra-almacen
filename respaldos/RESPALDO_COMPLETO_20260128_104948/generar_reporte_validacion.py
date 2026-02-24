from app import app
from src.models.inventario import Producto, MovimientoInventario
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime
from sqlalchemy import func

with app.app_context():
    # Obtener todos los productos
    productos = Producto.query.all()
    print(f"Total de productos: {len(productos)}")

    # Crear workbook
    wb = openpyxl.Workbook()
    ws_detail = wb.active
    ws_detail.title = "Validacion Inventario"
    ws_resumen = wb.create_sheet("Resumen")

    # Estilos
    header_fill = PatternFill(
        start_color="4472C4", end_color="4472C4", fill_type="solid"
    )
    header_font = Font(bold=True, color="FFFFFF", size=11)
    center_align = Alignment(horizontal="center", vertical="center")
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Encabezados (10 columnas ahora)
    headers = [
        "SKU",
        "Nombre",
        "Inventario Inicial",
        "Inventario Recibido",
        "Requisiciones Entregadas",
        "Inventario Actual",
        "Stock Real",
        "Stock Esperado",
        "Diferencia",
        "Estado",
    ]

    for col, header in enumerate(headers, 1):
        cell = ws_detail.cell(row=1, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align
        cell.border = border

    # Datos
    row = 2
    errores = 0
    advertencias = 0
    correctos = 0

    for producto in productos:
        # INVENTARIO INICIAL: Suma de Órdenes de Compra (las 11 OC reales)
        # OC: 927, 926, 909, 910, 908, 891, 890, 894, 892, 865, 859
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

        inventario_inicial = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompra.numero.in_(ordenes_compra_reales),
            )
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        )
        inventario_inicial = inventario_inicial if inventario_inicial else 0

        # INVENTARIO RECIBIDO: Suma de Órdenes de Compra (las 11 OC reales)
        inventario_recibido = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompra.numero.in_(ordenes_compra_reales),
            )
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        )
        inventario_recibido = inventario_recibido if inventario_recibido else 0

        # Requisiciones entregadas
        total_req = (
            RequisicionDetalle.query.join(Requisicion)
            .filter(
                RequisicionDetalle.producto_id == producto.id,
                Requisicion.estado == "Entregada",
            )
            .with_entities(func.sum(RequisicionDetalle.cantidad_entregada))
            .scalar()
        )
        total_req = total_req if total_req else 0

        # Inventario Actual (stock actual del producto)
        inventario_actual = producto.stock_actual

        # Stock real (igual a inventario actual)
        stock_real = producto.stock_actual

        # Stock esperado: Inventario Recibido - Requisiciones Entregadas
        stock_esperado = inventario_recibido - total_req

        # Diferencia
        diferencia = stock_real - stock_esperado

        # Determinar estado
        if diferencia == 0:
            estado = "OK"
            correctos += 1
            estado_fill = PatternFill(
                start_color="70AD47", end_color="70AD47", fill_type="solid"
            )
            estado_font = Font(color="FFFFFF", bold=True)
        elif abs(diferencia) <= 1:
            estado = "ADVERTENCIA"
            advertencias += 1
            estado_fill = PatternFill(
                start_color="FFC000", end_color="FFC000", fill_type="solid"
            )
            estado_font = Font(color="000000", bold=True)
        else:
            estado = "ERROR"
            errores += 1
            estado_fill = PatternFill(
                start_color="FF0000", end_color="FF0000", fill_type="solid"
            )
            estado_font = Font(color="FFFFFF", bold=True)

        # Insertar fila
        ws_detail.cell(row=row, column=1).value = producto.sku
        ws_detail.cell(row=row, column=2).value = producto.nombre
        ws_detail.cell(row=row, column=3).value = inventario_inicial
        ws_detail.cell(row=row, column=4).value = inventario_recibido
        ws_detail.cell(row=row, column=5).value = total_req
        ws_detail.cell(row=row, column=6).value = inventario_actual
        ws_detail.cell(row=row, column=7).value = stock_real
        ws_detail.cell(row=row, column=8).value = stock_esperado
        ws_detail.cell(row=row, column=9).value = diferencia
        ws_detail.cell(row=row, column=10).value = estado

        # Aplicar estilos
        for col in range(1, 11):
            cell = ws_detail.cell(row=row, column=col)
            cell.border = border
            if col in [3, 4, 5, 6, 7, 8, 9]:
                cell.alignment = center_align
            if col == 10:
                cell.fill = estado_fill
                cell.font = estado_font
                cell.alignment = center_align

        row += 1

    # Ajustar ancho de columnas
    ws_detail.column_dimensions["A"].width = 12
    ws_detail.column_dimensions["B"].width = 35
    ws_detail.column_dimensions["C"].width = 14
    ws_detail.column_dimensions["D"].width = 14
    ws_detail.column_dimensions["E"].width = 20
    ws_detail.column_dimensions["F"].width = 16
    ws_detail.column_dimensions["G"].width = 12
    ws_detail.column_dimensions["H"].width = 16
    ws_detail.column_dimensions["I"].width = 12
    ws_detail.column_dimensions["J"].width = 14

    # Resumen
    ws_resumen["A1"] = "RESUMEN DE VALIDACIÓN"
    ws_resumen["A1"].font = Font(bold=True, size=12)

    ws_resumen["A3"] = "Total de Productos:"
    ws_resumen["B3"] = len(productos)

    ws_resumen["A4"] = "Correctos (OK):"
    ws_resumen["B4"] = correctos
    ws_resumen["B4"].fill = PatternFill(
        start_color="70AD47", end_color="70AD47", fill_type="solid"
    )
    ws_resumen["B4"].font = Font(color="FFFFFF", bold=True)

    ws_resumen["A5"] = "Advertencias:"
    ws_resumen["B5"] = advertencias
    ws_resumen["B5"].fill = PatternFill(
        start_color="FFC000", end_color="FFC000", fill_type="solid"
    )

    ws_resumen["A6"] = "Errores:"
    ws_resumen["B6"] = errores
    ws_resumen["B6"].fill = PatternFill(
        start_color="FF0000", end_color="FF0000", fill_type="solid"
    )
    ws_resumen["B6"].font = Font(color="FFFFFF", bold=True)

    ws_resumen["A8"] = f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

    ws_resumen.column_dimensions["A"].width = 25
    ws_resumen.column_dimensions["B"].width = 15

    # Guardar
    ruta = r"C:\Users\francisco.castaneda\almacen-pinfra\REPORTE_VALIDACION_104_PRODUCTOS_v3.xlsx"
    wb.save(ruta)

    print(f"\n[OK] REPORTE GENERADO CORRECTAMENTE")
    print(f"\n[RESUMEN]:")
    print(f"  Total Productos: {len(productos)}")
    print(f"  Correctos (OK): {correctos}")
    print(f"  Advertencias: {advertencias}")
    print(f"  Errores: {errores}")
    print(f"\n[RUTA]: {ruta}")
