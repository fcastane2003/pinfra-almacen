import openpyxl
from decimal import Decimal
from app import app, db
from src.models import Producto

# Leer datos del Excel
excel_file = "REPORTE_VALIDACION_104_PRODUCTOS_v3.xlsx"
wb = openpyxl.load_workbook(excel_file)
ws = wb.active

# Diccionario para almacenar los datos del Excel
datos_excel = {}

# Saltar encabezados (fila 1)
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    inventario_inicial = ws.cell(row=row_idx, column=3).value
    inventario_recibido = ws.cell(row=row_idx, column=4).value
    requisiciones_entregadas = ws.cell(row=row_idx, column=5).value

    if sku and nombre:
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

# Analizar y clasificar errores
resultados = {"ok": [], "advertencia": [], "error": []}

with app.app_context():
    for sku, datos in sorted(datos_excel.items()):
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            resultados["error"].append(
                {
                    "sku": sku,
                    "nombre": datos["nombre"],
                    "razon": "PRODUCTO NO ENCONTRADO EN BD",
                }
            )
            continue

        stock_real = float(producto.stock_actual) if producto.stock_actual else 0
        stock_esperado = (
            datos["inventario_inicial"]
            + datos["inventario_recibido"]
            - datos["requisiciones_entregadas"]
        )
        diferencia = stock_real - float(stock_esperado)

        resultado = {
            "sku": sku,
            "nombre": datos["nombre"],
            "inv_inicial": datos["inventario_inicial"],
            "inv_recibido": datos["inventario_recibido"],
            "req_entregadas": datos["requisiciones_entregadas"],
            "stock_esperado": stock_esperado,
            "stock_real": stock_real,
            "diferencia": diferencia,
        }

        if diferencia == 0:
            resultados["ok"].append(resultado)
        elif abs(diferencia) <= 1:
            resultados["advertencia"].append(resultado)
        else:
            resultados["error"].append(resultado)

# Imprimir resumen
print(f"\n{'='*100}")
print(f"RESUMEN CONSOLIDADO DE ERRORES")
print(f"{'='*100}\n")

print(f"[OK] Productos correctos: {len(resultados['ok'])}")
print(f"[ADVERTENCIA] Productos con advertencia: {len(resultados['advertencia'])}")
print(f"[ERROR] Productos con error: {len(resultados['error'])}")
print(
    f"TOTAL: {len(resultados['ok']) + len(resultados['advertencia']) + len(resultados['error'])}\n"
)

# Imprimir advertencias
if resultados["advertencia"]:
    print(f"{'='*100}")
    print(f"ADVERTENCIAS (diferencia <=1)")
    print(f"{'='*100}\n")
    for r in resultados["advertencia"]:
        print(f"{r['sku']} - {r['nombre']}")
        print(
            f"  Stock Esperado: {r['stock_esperado']}, Stock Real: {r['stock_real']}, Diferencia: {r['diferencia']}\n"
        )

# Imprimir errores ordenados por magnitud
if resultados["error"]:
    print(f"{'='*100}")
    print(f"ERRORES - ORDENADOS POR MAGNITUD (de mayor a menor)")
    print(f"{'='*100}\n")

    # Ordenar por valor absoluto de diferencia
    errores_ordenados = sorted(
        resultados["error"], key=lambda x: abs(x.get("diferencia", 0)), reverse=True
    )

    for idx, r in enumerate(errores_ordenados, 1):
        if "razon" in r:
            print(f"{idx}. {r['sku']} - {r['nombre']}")
            print(f"   Razon: {r['razon']}\n")
        else:
            print(f"{idx}. {r['sku']} - {r['nombre']}")
            print(
                f"   Inv.Inicial: {r['inv_inicial']}, + Inv.Recibido: {r['inv_recibido']}, - Req.Entregadas: {r['req_entregadas']}"
            )
            print(
                f"   Stock Esperado: {r['stock_esperado']}, Stock Real: {r['stock_real']}"
            )
            print(
                f"   Diferencia: {r['diferencia']} (EXCESO) "
                if r["diferencia"] > 0
                else f"   Diferencia: {r['diferencia']} (FALTA)\n"
            )

print(f"\n{'='*100}")
print(f"FIN DEL RESUMEN")
print(f"{'='*100}\n")
