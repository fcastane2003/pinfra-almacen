#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app, db
from src.models import Producto, TrazabilidadLotesFifo, RequisicionDetalle
from sqlalchemy import func

app.app_context().push()

print("\n" + "=" * 100)
print("DIAGNOSTICO DE DISCREPANCIA STOCK - TODOS LOS PRODUCTOS")
print("=" * 100)

# Obtener todos los productos
productos = db.session.query(Producto).filter(Producto.activo == True).all()

productos_con_discrepancia = []
productos_balanceados = []

for producto in productos:
    # Calcular totales de lotes
    lotes = (
        db.session.query(TrazabilidadLotesFifo).filter_by(producto_id=producto.id).all()
    )

    total_inicial = sum(l.cantidad_inicial for l in lotes)
    total_distribuida = sum(l.cantidad_distribuida for l in lotes)
    total_disponible = sum(l.cantidad_disponible for l in lotes)

    # Calcular ecuacion
    stock_esperado = total_inicial - total_distribuida
    diferencia = producto.stock_actual - stock_esperado

    # Clasificar
    if abs(diferencia) > 0.01:  # Tolerancia por decimales
        productos_con_discrepancia.append(
            {
                "id": producto.id,
                "sku": producto.sku,
                "nombre": producto.nombre,
                "stock_actual": producto.stock_actual,
                "stock_esperado": stock_esperado,
                "diferencia": diferencia,
                "total_lotes_inicial": total_inicial,
                "total_distribuida": total_distribuida,
                "total_disponible": total_disponible,
                "num_lotes": len(lotes),
            }
        )
    else:
        productos_balanceados.append(
            {
                "id": producto.id,
                "sku": producto.sku,
                "nombre": producto.nombre,
                "stock_actual": producto.stock_actual,
            }
        )

# Mostrar resultados
print(f"\n[RESUMEN GENERAL]")
print(f"Total productos activos: {len(productos)}")
print(f"Productos con discrepancia: {len(productos_con_discrepancia)}")
print(f"Productos balanceados: {len(productos_balanceados)}")

if productos_con_discrepancia:
    print(f"\n[PRODUCTOS CON DISCREPANCIA - NECESITAN LOTE INICIAL]")
    print(
        f"\n{'SKU':<15} {'Nombre':<40} {'Stock':<8} {'Esperado':<8} {'Diferencia':<10}"
    )
    print("-" * 100)

    for prod in sorted(
        productos_con_discrepancia, key=lambda x: x["diferencia"], reverse=True
    ):
        print(
            f"{prod['sku']:<15} {prod['nombre']:<40} {prod['stock_actual']:<8.0f} {prod['stock_esperado']:<8.0f} {prod['diferencia']:<10.0f}"
        )

    # Guardar lista para procesamiento
    print(f"\n[PRODUCTOS A PROCESAR - {len(productos_con_discrepancia)}]")
    for i, prod in enumerate(productos_con_discrepancia, 1):
        print(
            f"  {i}. Producto ID {prod['id']:3d}: {prod['diferencia']:6.0f} unidades faltantes"
        )

print(f"\n[PRODUCTOS BALANCEADOS - {len(productos_balanceados)}]")
print(f"Estos productos ya tienen stock correcto en FIFO (ejemplo de los primeros 5):")
for prod in productos_balanceados[:5]:
    print(f"  - {prod['sku']}: {prod['nombre']}")
if len(productos_balanceados) > 5:
    print(f"  ... y {len(productos_balanceados) - 5} mas")

db.session.rollback()

print("\n" + "=" * 100)
print(f"Archivo de configuracion generado para proxima fase")
print("=" * 100 + "\n")

# Guardar informacion para script siguiente
import json

# Convertir Decimal a float
productos_json = []
for p in productos_con_discrepancia:
    p_copy = p.copy()
    p_copy["stock_actual"] = float(p_copy["stock_actual"])
    p_copy["stock_esperado"] = float(p_copy["stock_esperado"])
    p_copy["diferencia"] = float(p_copy["diferencia"])
    p_copy["total_lotes_inicial"] = float(p_copy["total_lotes_inicial"])
    p_copy["total_distribuida"] = float(p_copy["total_distribuida"])
    p_copy["total_disponible"] = float(p_copy["total_disponible"])
    productos_json.append(p_copy)

with open("discrepancias_productos.json", "w", encoding="utf-8") as f:
    json.dump(productos_json, f, ensure_ascii=False, indent=2)
    print(
        f"[OK] Guardado: discrepancias_productos.json ({len(productos_json)} productos)"
    )
