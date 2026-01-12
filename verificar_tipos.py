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

    # Verificar PROD-009
    print(
        f'Excel PROD-009: {excel_data["PROD-009"]} (tipo: {type(excel_data["PROD-009"]).__name__})'
    )

    prod = Producto.query.filter_by(sku="PROD-009").first()
    print(
        f"BD PROD-009: {prod.stock_actual} (tipo: {type(prod.stock_actual).__name__})"
    )
    print(f'Son iguales: {prod.stock_actual == excel_data["PROD-009"]}')
    print(f'Diferencia: {prod.stock_actual - excel_data["PROD-009"]}')
