#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CORRECCIÓN DE STOCKS DESDE EXCEL
Script autónomo con Flask context correcto
"""

import sys
import os
from datetime import datetime

# Importe inicial con app context
from app import app, db
from src.models.inventario import Producto, MovimientoInventario
from src.models.usuarios import Usuario
import openpyxl

# Ruta del Excel
EXCEL_PATH = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"

print("\n" + "=" * 100)
print("CORRECCIÓN AUTOMÁTICA DE STOCKS DESDE EXCEL")
print("=" * 100)

print("\n[1/4] Leyendo archivo Excel...")
try:
    wb = openpyxl.load_workbook(EXCEL_PATH)
    ws = wb.active
    print(f"✓ Archivo encontrado")
except Exception as e:
    print(f"✗ Error: {e}")
    sys.exit(1)

# Parsear datos
datos_excel = {}
for row_idx in range(2, ws.max_row + 1):
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    real = ws.cell(row=row_idx, column=7).value

    if sku and nombre:
        if real == "PENDIENTE":
            datos_excel[sku] = ("PENDIENTE", nombre)
        else:
            try:
                datos_excel[sku] = (float(real) if real else 0, nombre)
            except:
                datos_excel[sku] = (0, nombre)

print(f"✓ {len(datos_excel)} productos leídos\n")

print("[2/4] Conectando a base de datos...")

with app.app_context():
    # Obtener usuario admin
    admin_user = Usuario.query.filter_by(username="admin").first()
    if not admin_user:
        print("✗ Usuario admin no encontrado")
        sys.exit(1)
    print(f"✓ Usuario admin encontrado: ID={admin_user.id}\n")

    print("[3/4] Actualizando stocks...\n")

    actualizados = 0
    pendientes = 0
    no_encontrados = 0
    cambios = []

    for sku, (valor, nombre) in datos_excel.items():
        producto = Producto.query.filter_by(sku=sku).first()

        if not producto:
            no_encontrados += 1
            continue

        stock_anterior = float(producto.stock_actual) if producto.stock_actual else 0

        if valor == "PENDIENTE":
            pendientes += 1
        else:
            # Verificar si hay cambio
            if abs(stock_anterior - valor) > 0.001:
                # Crear movimiento de inventario
                mov = MovimientoInventario(
                    producto_id=producto.id,
                    tipo="AJUSTE_INVENTARIO",
                    cantidad=abs(valor - stock_anterior),
                    referencia_id=None,
                    referencia_tipo="CORRECCION_EXCEL",
                    observaciones=f"Ajuste desde REPORTE_DISCREPANCIAS: {stock_anterior} → {valor}",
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
                print(f"  ✓ {sku}: {stock_anterior:.2f} → {valor:.2f}")

    print(f"\n[4/4] Guardando {actualizados} cambios en la base de datos...")

    try:
        db.session.commit()
        print("✓ Cambios guardados exitosamente\n")
    except Exception as e:
        print(f"✗ Error al guardar: {e}")
        db.session.rollback()
        sys.exit(1)

# Resumen
print("=" * 100)
print("✓ CORRECCIÓN COMPLETADA EXITOSAMENTE")
print("=" * 100)

print(
    f"""
ESTADÍSTICAS:
  • Productos actualizados: {actualizados}
  • Productos PENDIENTE (no modificar): {pendientes}
  • Productos no encontrados: {no_encontrados}
  • Productos procesados: {len(datos_excel)}

PRÓXIMOS PASOS:

  1. ✓ COMPLETADO: Stocks corregidos
  
  2. PENDIENTE: Investigar 3 requisiciones bloqueadas
     - REQ-230126-025: Stock insuficiente
     - REQ-230126-035: Stock insuficiente  
     - REQ-230126-039: Stock insuficiente
  
  3. PENDIENTE: Marcar 4 productos como PENDIENTE
     - PROD-086: Disco Melamina 20
     - PROD-087: Disco Bonette 19
     - PROD-098: Cuñas de 3 Pulgadas
     - PROD-099: Espátula Flexible de 2 pulgadas
  
  4. PENDIENTE: Verificar que los cambios se reflejen en el sistema
"""
)

if cambios and len(cambios) <= 20:
    print("\nDETALLE DE CAMBIOS:")
    print("-" * 100)
    for item in cambios:
        print(
            f"  {item['sku']:12} {item['nombre']:30} {item['anterior']:8.2f} → {item['actual']:8.2f}"
        )
    print("-" * 100)

print("\n")
