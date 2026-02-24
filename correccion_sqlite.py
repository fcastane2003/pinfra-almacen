#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CORRECCIÓN DE STOCKS DESDE EXCEL
Versión con Flask de forma correcta
"""

import os
import sys

# Asegurar que estamos en el directorio correcto
if not os.path.exists("app.py"):
    print("Error: Debe ejecutarse desde la raíz del proyecto")
    sys.exit(1)

# Importar Flask app
from app import app, db
from src.models.productos import Producto
from src.models.movimientos_inventario import MovimientoInventario
from src.models.usuarios import Usuario
import openpyxl
from datetime import datetime

# Cargar Excel
EXCEL_PATH = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"

print("\n" + "=" * 100)
print("CORRECCIÓN DE STOCKS DESDE REPORTE_DISCREPANCIAS.xlsx")
print("=" * 100)

print("\n[1/4] Leyendo Excel...")
try:
    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb.active
    print(f"✓ Archivo encontrado")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

datos_excel = {}
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    real = ws.cell(row=row_idx, column=7).value

    if real == "PENDIENTE":
        datos_excel[sku] = ("PENDIENTE", nombre)
    else:
        datos_excel[sku] = (float(real) if real else 0, nombre)

print(f"✓ {len(datos_excel)} productos leídos del Excel")

print("\n[2/4] Validando productos en BD...")

with app.app_context():
    # Obtener usuario admin
    admin_user = Usuario.query.filter_by(username="admin").first()
    if not admin_user:
        print("✗ Usuario admin no encontrado")
        sys.exit(1)
    print(f"✓ Usuario admin encontrado")

    actualizados = 0
    pendientes = 0
    no_encontrados = 0
    cambios = []

    print("\n[3/4] Actualizando stocks...\n")

    for sku, (valor, nombre) in datos_excel.items():
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            no_encontrados += 1
            continue

        stock_anterior = float(producto.stock_actual) if producto.stock_actual else 0

        if valor == "PENDIENTE":
            pendientes += 1
        else:
            if abs(stock_anterior - valor) > 0.001:
                # Crear movimiento
                mov = MovimientoInventario(
                    producto_id=producto.id,
                    tipo="AJUSTE_INVENTARIO",
                    cantidad=abs(valor - stock_anterior),
                    referencia_id=None,
                    referencia_tipo="CORRECCION_EXCEL",
                    observaciones=f"Ajuste: {stock_anterior} → {valor}",
                    usuario_id=admin_user.id,
                )

                # Actualizar producto
                producto.stock_actual = valor

                db.session.add(mov)
                db.session.add(producto)

                cambios.append(
                    {
                        "sku": sku,
                        "nombre": nombre,
                        "anterior": stock_anterior,
                        "actual": valor,
                        "diferencia": valor - stock_anterior,
                    }
                )

                actualizados += 1

    print("\n[4/4] Guardando cambios...")

    try:
        db.session.commit()
        print("✓ Cambios guardados exitosamente\n")
    except Exception as e:
        print(f"✗ Error: {e}")
        db.session.rollback()
        sys.exit(1)

# Resumen
print("=" * 100)
print("RESUMEN DE CORRECCIÓN")
print("=" * 100)

print(f"\n✓ Productos actualizados: {actualizados}")
print(f"⏳ Productos PENDIENTE (no modificar): {pendientes}")

if no_encontrados:
    print(f"⚠️  Productos no encontrados en BD: {no_encontrados}")

if cambios:
    print(f"\n📊 Principales cambios de stock:\n")
    cambios.sort(key=lambda x: abs(x["diferencia"]), reverse=True)

    for idx, item in enumerate(cambios[:15], 1):
        print(f"   {idx}. {item['sku']}: {item['nombre']}")
        print(
            f"      {item['anterior']:.2f} → {item['actual']:.2f} (Δ {item['diferencia']:+.2f})"
        )

    if len(cambios) > 15:
        print(f"\n   ... y {len(cambios) - 15} más")

print("\n" + "=" * 100)
print("[✓] CORRECCIÓN COMPLETADA EXITOSAMENTE")
print("=" * 100)

print(
    """
PRÓXIMOS PASOS:

1. ✓ REALIZADO: Stocks actualizados
   
2. PENDIENTE: Investigar requisiciones bloqueadas
   - REQ-230126-025: Escoba plástico grande (PROD-027) 
   - REQ-230126-035: Pino del Bosque (PROD-068)
   - REQ-230126-039: Pino del Bosque (PROD-068)
   
3. PENDIENTE: Marcar productos como PENDIENTE
   - PROD-086: Disco Melamina 20
   - PROD-087: Disco Bonette 19
   - PROD-098: Cuñas de 3 Pulgadas
   - PROD-099: Espátula Flexible de 2 pulgadas
   
4. PENDIENTE: Ejecutar verificación
   python verificar_correccion_sqlite.py
"""
)

print("\n")
