#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app, db
from src.models import Producto, TrazabilidadLotesFifo
from sqlalchemy import func

app.app_context().push()

print("\n" + "=" * 100)
print("VERIFICACION FINAL - TODOS LOS PRODUCTOS BALANCEADOS")
print("=" * 100)

# Obtener todos los productos
productos = db.session.query(Producto).filter(Producto.activo == True).all()

productos_balanceados = 0
productos_desbalanceados = 0
desbalances = []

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
        productos_desbalanceados += 1
        desbalances.append(
            {
                "sku": producto.sku,
                "nombre": producto.nombre,
                "stock_actual": producto.stock_actual,
                "stock_esperado": stock_esperado,
                "diferencia": diferencia,
            }
        )
    else:
        productos_balanceados += 1

print(f"\n[RESUMEN GENERAL]")
print(f"Total productos activos: {len(productos)}")
print(f"Productos balanceados: {productos_balanceados}")
print(f"Productos desbalanceados: {productos_desbalanceados}")

if productos_desbalanceados > 0:
    print(f"\n[PRODUCTOS AUN DESBALANCEADOS]")
    for des in desbalances[:10]:
        print(f"  {des['sku']}: {des['diferencia']:.0f} unidades")
    if len(desbalances) > 10:
        print(f"  ... y {len(desbalances) - 10} mas")
else:
    print(f"\n[EXITO] TODOS LOS PRODUCTOS ESTAN BALANCEADOS!")

# Calcular estadisticas globales
total_stock_inventario = sum(p.stock_actual for p in productos)
total_stock_fifo = 0
for producto in productos:
    lotes = (
        db.session.query(TrazabilidadLotesFifo).filter_by(producto_id=producto.id).all()
    )
    total_stock_fifo += sum(l.cantidad_disponible for l in lotes)

print(f"\n[ESTADISTICAS GLOBALES]")
print(f"Stock total en tabla productos: {total_stock_inventario:.0f} unidades")
print(f"Stock total disponible FIFO: {total_stock_fifo:.0f} unidades")
print(f"Diferencia total: {total_stock_inventario - total_stock_fifo:.0f} unidades")

if abs(total_stock_inventario - total_stock_fifo) < 0.01:
    print(f"\n[OK] Sistema totalmente equilibrado")

db.session.rollback()

print("\n" + "=" * 100 + "\n")
