import openpyxl
from app import create_app
from src.models import Producto

app = create_app()
with app.app_context():
    wb = openpyxl.load_workbook("COMPARTIDOS/INVENTARIO_2025.xlsx")
    ws = wb.active

    excel_data = {}
    for idx, row in enumerate(ws.iter_rows(values_only=True), 1):
        if idx > 1:
            sku = row[0]
            stock = row[4]
            if sku:
                excel_data[sku] = stock

    productos = Producto.query.all()
    diferencias = []

    for prod in productos:
        if prod.sku in excel_data:
            if float(prod.stock_actual) != float(excel_data[prod.sku]):
                diferencias.append(
                    {
                        "sku": prod.sku,
                        "nombre": prod.nombre[:35],
                        "excel": excel_data[prod.sku],
                        "bd": float(prod.stock_actual),
                    }
                )

    print(f"Total diferencias encontradas: {len(diferencias)}")
    for diff in diferencias[:20]:
        print(
            f"{diff['sku']:<12} | {diff['nombre']:<35} | Excel: {diff['excel']:<8} | BD: {diff['bd']:<8}"
        )
