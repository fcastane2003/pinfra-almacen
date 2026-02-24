"""
VERIFICACIÓN COMPLETA DE CORRECCIÓN
Valida que los cambios se hayan aplicado correctamente
"""

import os

os.environ["FLASK_ENV"] = "production"

import openpyxl
from flask import Flask
from src.database import db
from src.models.productos import Producto
from src.models.requisiciones import Requisicion
from src.models.requisiciones_detalle import RequisicionDetalle

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pinfra.db"
app.config["SQLALCHEMY_ECHO"] = False
db.init_app(app)

# Cargar Excel para comparar
ruta_excel = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"
wb = openpyxl.load_workbook(ruta_excel)
ws = wb.active

datos_excel = {}
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    real = ws.cell(row=row_idx, column=7).value

    if real == "PENDIENTE":
        datos_excel[sku] = "PENDIENTE"
    else:
        datos_excel[sku] = real or 0

print("\n" + "=" * 100)
print("VERIFICACIÓN DE CORRECCIÓN DE DISCREPANCIAS")
print("=" * 100)

with app.app_context():
    correctos = 0
    incorrectos = []
    pendientes_encontrados = []

    print("\n[1/3] Validando stocks...\n")

    for sku, valor_excel in datos_excel.items():
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            incorrectos.append({"sku": sku, "error": "Producto no encontrado en BD"})
            continue

        if valor_excel == "PENDIENTE":
            pendientes_encontrados.append({"sku": sku, "nombre": producto.nombre})
        else:
            valor_excel = float(valor_excel)
            valor_bd = float(producto.stock_actual) if producto.stock_actual else 0

            if abs(valor_bd - valor_excel) > 0.01:
                incorrectos.append(
                    {
                        "sku": sku,
                        "nombre": producto.nombre,
                        "esperado": valor_excel,
                        "encontrado": valor_bd,
                        "diferencia": valor_bd - valor_excel,
                    }
                )
            else:
                correctos += 1

    print(f"✓ Productos con stock correcto: {correctos}")
    print(f"⚠️  Productos con discrepancias: {len(incorrectos)}")
    print(f"⏳ Productos PENDIENTE: {len(pendientes_encontrados)}")

    if incorrectos:
        print("\nProductos con discrepancias:")
        for item in incorrectos[:5]:
            if "error" in item:
                print(f"  {item['sku']}: {item['error']}")
            else:
                print(f"  {item['sku']}: {item['nombre']}")
                print(
                    f"     Esperado: {item['esperado']}, Encontrado: {item['encontrado']}, Δ: {item['diferencia']:+.2f}"
                )
        if len(incorrectos) > 5:
            print(f"  ... y {len(incorrectos) - 5} más")

    print("\n[2/3] Verificando requisiciones bloqueadas...\n")

    # Requisiciones que deberían estar bloqueadas
    requisiciones_bloqueadas = [
        ("REQ-230126-025", "Escoba plástico grande"),
        ("REQ-230126-035", "Pino del Bosque"),
        ("REQ-230126-039", "Pino del Bosque"),
    ]

    bloqueadas_encontradas = 0
    desbloqueadas = 0

    for numero, producto_nombre in requisiciones_bloqueadas:
        req = Requisicion.query.filter_by(numero=numero).first()
        if req:
            if req.estado in ["Pendiente", "Aprobada"]:
                print(f"  {numero}: {req.estado} - {producto_nombre}")
                bloqueadas_encontradas += 1
            else:
                print(f"  {numero}: {req.estado} - {producto_nombre} (DESBLOQUEADA)")
                desbloqueadas += 1
        else:
            print(f"  {numero}: NO ENCONTRADA")

    print(f"\n  Requisiciones bloqueadas: {bloqueadas_encontradas}")
    print(f"  Requisiciones desbloqueadas: {desbloqueadas}")

    print("\n[3/3] Estadísticas generales...\n")

    total_productos = Producto.query.count()
    productos_sin_stock = Producto.query.filter(Producto.stock_actual == 0).count()
    productos_con_stock = Producto.query.filter(Producto.stock_actual > 0).count()

    print(f"  Total de productos: {total_productos}")
    print(f"  Productos sin stock: {productos_sin_stock}")
    print(f"  Productos con stock: {productos_con_stock}")

    # Calcular totales
    total_stock = db.session.query(db.func.sum(Producto.stock_actual)).scalar() or 0
    print(f"  Stock total en sistema: {total_stock:.2f} unidades")

# Resultado final
print("\n" + "=" * 100)
if len(incorrectos) == 0 and desbloqueadas == 0:
    print("✓ VERIFICACIÓN COMPLETADA - TODOS LOS CAMBIOS SON CORRECTOS")
elif len(incorrectos) == 0 and desbloqueadas > 0:
    print("✓ VERIFICACIÓN COMPLETADA - ALGUNOS CAMBIOS COMPLETADOS")
    print(f"  ⚠️  {desbloqueadas} requisiciones requieren atención")
else:
    print("⚠️  VERIFICACIÓN COMPLETADA - HAY DISCREPANCIAS PENDIENTES")
    print(f"  {len(incorrectos)} productos aún tienen diferencias")

print("=" * 100 + "\n")
