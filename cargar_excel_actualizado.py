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

wb = openpyxl.load_workbook("REPORTE_VALIDACION_104_PRODUCTOS_v3.xlsx")
ws = wb.active

# Diccionario para almacenar los datos del Excel
datos_excel = {}

print(f"{'='*100}")
print(f"LEYENDO DATOS DEL EXCEL ACTUALIZADO")
print(f"{'='*100}\n")

# Saltar encabezados (fila 1)
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    inventario_inicial = ws.cell(row=row_idx, column=3).value
    inventario_recibido = ws.cell(row=row_idx, column=4).value
    requisiciones_entregadas = ws.cell(row=row_idx, column=5).value

    if sku and nombre:
        # Convertir a número si es necesario
        inv_inicial = float(inventario_inicial) if inventario_inicial else 0
        inv_recibido = float(inventario_recibido) if inventario_recibido else 0
        req_entregadas = (
            float(requisiciones_entregadas) if requisiciones_entregadas else 0
        )

        datos_excel[sku] = {
            "nombre": nombre,
            "inventario_inicial": inv_inicial,
            "inventario_recibido": inv_recibido,
            "requisiciones_entregadas": req_entregadas,
        }

        print(
            f"{sku}: Inv.Inicial={inv_inicial}, Inv.Recibido={inv_recibido}, Req.Entregadas={req_entregadas}"
        )

print(f"\n{'='*100}")
print(f"TOTAL PRODUCTOS CARGADOS: {len(datos_excel)}")
print(f"{'='*100}\n")

# Ahora comparar con la BD para identificar errores
with app.app_context():
    print(f"{'='*100}")
    print(f"ANÁLISIS DE ERRORES - COMPARACIÓN BD vs EXCEL")
    print(f"{'='*100}\n")

    for sku, datos in sorted(datos_excel.items()):
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            print(f"❌ {sku}: PRODUCTO NO ENCONTRADO EN BD")
            continue

        # Stock Real (actual) - convertir a float para comparación
        stock_real = float(producto.stock_actual) if producto.stock_actual else 0

        # Stock Esperado = Inventario Inicial + Inventario Recibido - Requisiciones
        stock_esperado = (
            datos["inventario_inicial"]
            + datos["inventario_recibido"]
            - datos["requisiciones_entregadas"]
        )

        # Diferencia
        diferencia = stock_real - float(stock_esperado)

        # Determinar estado
        if diferencia == 0:
            estado = "[OK]"
        elif abs(diferencia) <= 1:
            estado = "[ADVERTENCIA]"
        else:
            estado = "[ERROR]"

        print(f"{sku} - {datos['nombre']}")
        print(f"  Inventario Inicial: {datos['inventario_inicial']}")
        print(f"  + Inventario Recibido: {datos['inventario_recibido']}")
        print(f"  - Requisiciones Entregadas: {datos['requisiciones_entregadas']}")
        print(f"  = Stock Esperado: {stock_esperado}")
        print(f"  Stock Real (BD): {stock_real}")
        print(f"  Diferencia: {diferencia} {estado}\n")
