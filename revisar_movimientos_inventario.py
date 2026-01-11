#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app, db
from src.models import (
    Producto,
    TrazabilidadLotesFifo,
    DistribucionSalidasLote,
    Requisicion,
    RequisicionDetalle,
    OrdenCompra,
)
from sqlalchemy import func, desc
import json
from datetime import datetime

app.app_context().push()

PRODUCTO_ID = 65
print("=" * 80)
print("ANALISIS DETALLADO DE DISCREPANCIA DE STOCK - PRODUCTO 65")
print("=" * 80)

# Obtener producto
producto = db.session.query(Producto).filter_by(id=PRODUCTO_ID).first()
if not producto:
    print("Producto no encontrado")
    exit(1)

print(f"\n[PRODUCTO {PRODUCTO_ID}]")
print(f"SKU: {producto.sku}")
print(f"Nombre: {producto.nombre}")
print(f"Stock Actual: {producto.stock_actual:.2f}")
print(f"Creado en: {producto.creado_en}")

# Todos los lotes para este producto
lotes = (
    db.session.query(TrazabilidadLotesFifo)
    .filter_by(producto_id=PRODUCTO_ID)
    .order_by(TrazabilidadLotesFifo.fecha_entrada)
    .all()
)

print(f"\n[LOTES FIFO TOTALES: {len(lotes)}]")
total_inicial = 0
total_distribuida = 0
total_disponible = 0

for lote in lotes:
    total_inicial += lote.cantidad_inicial
    total_distribuida += lote.cantidad_distribuida
    total_disponible += lote.cantidad_disponible

    print(f"\n  {lote.numero_lote} (OC ID: {lote.orden_compra_id})")
    print(f"    Entrada: {lote.fecha_entrada}")
    print(f"    Inicial: {lote.cantidad_inicial:.2f}")
    print(f"    Distribuida: {lote.cantidad_distribuida:.2f}")
    print(f"    Disponible: {lote.cantidad_disponible:.2f}")

    # Verificar distribuciones para este lote
    distribuciones = (
        db.session.query(DistribucionSalidasLote).filter_by(lote_id=lote.id).all()
    )
    print(f"    Distribuciones registradas: {len(distribuciones)}")
    total_distribuido_verificado = sum(d.cantidad_asignada for d in distribuciones)
    print(f"    Total distribuido (verificado): {total_distribuido_verificado:.2f}")

print(f"\n[RESUMEN LOTES]")
print(f"  Total Inicial: {total_inicial:.2f}")
print(f"  Total Distribuida: {total_distribuida:.2f}")
print(f"  Total Disponible: {total_disponible:.2f}")
print(f"  Stock en Productos: {producto.stock_actual:.2f}")

print(f"\n[ANALISIS DE DISCREPANCIA]")
print(f"  Disponible en lotes: {total_disponible:.2f}")
print(f"  Stock en producto: {producto.stock_actual:.2f}")
diferencia = producto.stock_actual - total_disponible
print(f"  DIFERENCIA: {diferencia:.2f}")

if diferencia == 0:
    print("\n  [OK] NO HAY DISCREPANCIA - Sistema esta equilibrado")
elif diferencia > 0:
    print(
        f"\n  [!] HAY {diferencia:.2f} UNIDADES EN STOCK QUE NO ESTAN EN LOTES DISPONIBLES"
    )
    print(f"      Estas podrian ser:")
    print(f"      1. Parte de un lote ya distribuido pero aun en stock")
    print(f"      2. Inventario inicial sin asignacion a lote FIFO")
    print(f"      3. Diferencia fisica no registrada")
else:
    print(
        f"\n  [!] HAY {abs(diferencia):.2f} UNIDADES EN LOTES QUE NO APARECEN EN STOCK"
    )
    print(f"      Esto indica inconsistencia en los registros")

# Revisar si hay movimientos sin registrar
print(f"\n[REQUISICIONES CON ESTE PRODUCTO]")
requisicion_detalles = (
    db.session.query(RequisicionDetalle).filter_by(producto_id=PRODUCTO_ID).all()
)

total_solicitada = sum(rd.cantidad_solicitada for rd in requisicion_detalles)
total_entregada = sum(rd.cantidad_entregada for rd in requisicion_detalles)

print(f"  Detalles de requisición: {len(requisicion_detalles)}")
print(f"  Total solicitada: {total_solicitada:.2f}")
print(f"  Total entregada: {total_entregada:.2f}")

if total_solicitada == total_entregada:
    print(f"  [OK] Todas las requisiciones estan entregadas")
else:
    print(
        f"  [!] Hay {total_solicitada - total_entregada:.2f} unidades pendientes de entregar"
    )

# Comparacion final
print(f"\n[CONCLUSION]")
print(f"  Inventario disponible (lotes): {total_disponible:.2f}")
print(f"  Stock en tabla productos: {producto.stock_actual:.2f}")
print(f"  Requisiciones entregadas: {total_entregada:.2f}")
print(f"  Requisiciones pendientes: {total_solicitada - total_entregada:.2f}")

# Logica: De donde deberian venir las unidades?
print(f"\n[ECUACION DE BALANCE]")
print(f"  Lotes Inicial (de compras): {total_inicial:.2f}")
print(f"  - Requisiciones Entregadas: {total_entregada:.2f}")
print(f"  = Stock Disponible Esperado: {total_inicial - total_entregada:.2f}")
print(f"  Stock Actual en Productos: {producto.stock_actual:.2f}")
print(f"  Diferencia: {producto.stock_actual - (total_inicial - total_entregada):.2f}")

if producto.stock_actual == (total_inicial - total_entregada):
    print(f"  [OK] PERFECTO: El stock es = (Lotes Iniciales - Entregas)")
else:
    discrepancia = producto.stock_actual - (total_inicial - total_entregada)
    print(f"  [!] DISCREPANCIA: {discrepancia:.2f} unidades no contabilizadas")
    if discrepancia > 0:
        print(
            f"      Hay {discrepancia:.2f} unidades ADICIONALES que no vinieron de órdenes de compra"
        )
        print(
            f"      POSIBILIDAD: Inventario inicial sin movimiento de compra registrado"
        )
    else:
        print(f"      Faltan {abs(discrepancia):.2f} unidades registradas")

db.session.rollback()
print("\n" + "=" * 80)
