#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Revisar inventario inicial del producto 65
"""
from app import app, db
from src.models import Producto, TrazabilidadLotesFifo
import sys

sys.stdout.reconfigure(encoding="utf-8")

with app.app_context():
    producto_id = 65

    # 1. Información actual del producto
    producto = db.session.query(Producto).filter(Producto.id == producto_id).first()
    print("[PRODUCTO 65]")
    print(f"SKU: {producto.sku}")
    print(f"Nombre: {producto.nombre}")
    print(f"Stock Actual: {producto.stock_actual}")
    print(f"Stock Minimo: {producto.stock_minimo}")
    print(f"Stock Maximo: {producto.stock_maximo}")
    print(f"Costo Promedio: {producto.costo_promedio}")
    print(f"Costo Unitario: {producto.costo_unitario}")
    print(f"Creado en: {producto.creado_en}")
    print()

    # 2. Revisar lotes existentes
    lotes = (
        db.session.query(TrazabilidadLotesFifo)
        .filter(TrazabilidadLotesFifo.producto_id == producto_id)
        .order_by(TrazabilidadLotesFifo.fecha_entrada)
        .all()
    )

    print("[LOTES FIFO - ORDENADOS POR FECHA]")
    for lote in lotes:
        print(f"\n{lote.numero_lote}:")
        print(f"  Orden Compra ID: {lote.orden_compra_id}")
        print(f"  Fecha Entrada: {lote.fecha_entrada}")
        print(f"  Cantidad Inicial: {lote.cantidad_inicial}")
        print(f"  Cantidad Distribuida: {lote.cantidad_distribuida}")
        print(f"  Cantidad Disponible: {lote.cantidad_disponible}")
        print(f"  Proveedor ID: {lote.proveedor_id}")
        print(f"  Estado: {lote.estado}")
        print(f"  Creado en: {lote.creado_en}")

    # 3. Buscar si hay movimientos de inventario
    print("\n[ANALISIS]")
    total_lotes = sum(float(l.cantidad_inicial) for l in lotes)
    print(f"Total cantidad en lotes: {total_lotes}")
    print(f"Stock actual: {float(producto.stock_actual)}")

    # La diferencia podría ser inventario inicial
    diferencia = float(producto.stock_actual) - total_lotes
    print(f"Diferencia (Stock - Lotes): {diferencia}")

    if diferencia > 0:
        print(f"\n[CONCLUSION]")
        print(f"Hay {diferencia} unidades que aparecen como 'inventario inicial'")
        print("Estas unidades NO tienen asignado un lote FIFO.")
        print("\nRECOMENDACION:")
        print(f"Crear un lote FIFO para registrar estas {diferencia} unidades")
        print("Esto puede hacerse asignando un lote anterior u otro que no tenga")
        print("todas sus unidades iniciales contabilizadas.")
