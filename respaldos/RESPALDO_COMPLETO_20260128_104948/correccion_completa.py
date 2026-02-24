"""
SCRIPT DE CORRECCIÓN COMPLETA DE DISCREPANCIAS
Actualiza todos los stocks desde REPORTE_DISCREPANCIAS.xlsx

Uso: python corregcion_completa.py
"""

import os
import sys

# Configurar entorno
os.environ["FLASK_ENV"] = "production"

import openpyxl
from flask import Flask
from src.database import db
from src.models.productos import Producto
from src.models.usuarios import Usuario
from src.models.movimientos_inventario import MovimientoInventario
from datetime import datetime

# Crear aplicación Flask
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///pinfra.db"
app.config["SQLALCHEMY_ECHO"] = False
db.init_app(app)

# Cargar datos del Excel
print("\n[1/4] Leyendo REPORTE_DISCREPANCIAS.xlsx...")
ruta_excel = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"

try:
    wb = openpyxl.load_workbook(ruta_excel)
    ws = wb.active
    print(f"✓ Archivo encontrado: {ruta_excel}")
except Exception as e:
    print(f"✗ Error al leer Excel: {e}")
    sys.exit(1)

# Parsear datos
datos_excel = {}
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    inicial = ws.cell(row=row_idx, column=3).value or 0
    oc = ws.cell(row=row_idx, column=4).value or 0
    req = ws.cell(row=row_idx, column=5).value or 0
    inv_sistema = ws.cell(row=row_idx, column=6).value or 0
    real = ws.cell(row=row_idx, column=7).value

    if real == "PENDIENTE":
        real_fisico = "PENDIENTE"
    else:
        real_fisico = real or 0

    datos_excel[sku] = {
        "nombre": nombre,
        "inicial": inicial,
        "oc": oc,
        "req": req,
        "inv_sistema": inv_sistema,
        "real": real_fisico,
    }

print(f"✓ {len(datos_excel)} productos leídos del Excel")

# Procesamiento en base de datos
print("\n[2/4] Validando productos en base de datos...")

with app.app_context():
    actualizados = 0
    pendientes = []
    no_encontrados = []
    discrepancias_info = []

    # Obtener usuario admin para auditoría
    admin_user = Usuario.query.filter_by(username="admin").first()
    if not admin_user:
        print("✗ Usuario admin no encontrado")
        sys.exit(1)

    print(f"✓ Usuario admin encontrado: {admin_user.username}")

    print("\n[3/4] Actualizando stocks...")

    for sku, datos in datos_excel.items():
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            no_encontrados.append(sku)
            continue

        stock_anterior = float(producto.stock_actual) if producto.stock_actual else 0
        valor_real = datos["real"]

        if valor_real == "PENDIENTE":
            pendientes.append(
                {"sku": sku, "nombre": datos["nombre"], "oc": datos["oc"]}
            )
        else:
            valor_real = float(valor_real)

            if abs(stock_anterior - valor_real) > 0.001:  # Evitar cambios por redondeo
                # Registrar movimiento
                diferencia = valor_real - stock_anterior

                mov = MovimientoInventario(
                    producto_id=producto.id,
                    tipo="AJUSTE_INVENTARIO",
                    cantidad=abs(diferencia),
                    referencia_id=None,
                    referencia_tipo="CORRECCION_EXCEL",
                    observaciones=f"Ajuste desde REPORTE_DISCREPANCIAS.xlsx: {stock_anterior} → {valor_real}",
                    usuario_id=admin_user.id,
                )

                # Actualizar producto
                producto.stock_actual = valor_real

                db.session.add(mov)
                db.session.add(producto)

                discrepancias_info.append(
                    {
                        "sku": sku,
                        "nombre": datos["nombre"],
                        "anterior": stock_anterior,
                        "actual": valor_real,
                        "diferencia": diferencia,
                    }
                )

                actualizados += 1

    # Guardar cambios
    print("\n[4/4] Guardando cambios en la base de datos...")

    try:
        db.session.commit()
        print("✓ Cambios guardados exitosamente")
    except Exception as e:
        print(f"✗ Error al guardar cambios: {e}")
        db.session.rollback()
        sys.exit(1)

# Reporte final
print("\n" + "=" * 100)
print("RESUMEN DE CORRECCIÓN")
print("=" * 100)

print(f"\n✓ Productos actualizados: {actualizados}")
print(f"⏳ Productos PENDIENTE (no actualizar): {len(pendientes)}")
if pendientes:
    for item in pendientes:
        print(f"   - {item['sku']}: {item['nombre']} (OC: {item['oc']})")

if no_encontrados:
    print(f"\n⚠️  Productos no encontrados en BD: {len(no_encontrados)}")
    for sku in no_encontrados[:5]:
        print(f"   - {sku}")

if discrepancias_info:
    print(f"\n📊 Principales cambios de stock:\n")
    # Ordenar por diferencia (mayor primero)
    discrepancias_info.sort(key=lambda x: abs(x["diferencia"]), reverse=True)
    for idx, item in enumerate(discrepancias_info[:10], 1):
        print(f"   {idx}. {item['sku']}: {item['nombre']}")
        print(
            f"      {item['anterior']:.2f} → {item['actual']:.2f} (Δ {item['diferencia']:+.2f})"
        )

    if len(discrepancias_info) > 10:
        print(f"\n   ... y {len(discrepancias_info) - 10} más")

print("\n" + "=" * 100)
print("[✓] CORRECCIÓN COMPLETADA EXITOSAMENTE")
print("=" * 100)

print(
    """
PRÓXIMOS PASOS:
1. Revisar las 3 requisiciones bloqueadas:
   - REQ-230126-025: Escoba plástico grande (PROD-027)
   - REQ-230126-035: Pino del Bosque (PROD-068)
   - REQ-230126-039: Pino del Bosque (PROD-068)

2. Investigar por qué estos productos tienen stock 0

3. Ejecutar verificar_correccion_completa.py para validar

4. Marcar 4 productos PENDIENTE en el sistema
"""
)

print("\n")
