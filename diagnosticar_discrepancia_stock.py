#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Diagnosticar discrepancia de stock en producto 65
"""
from app import app, db
from src.models import (
    Producto,
    TrazabilidadLotesFifo,
    DistribucionSalidasLote,
    RequisicionDetalle,
    Requisicion,
)
import sys

sys.stdout.reconfigure(encoding="utf-8")

with app.app_context():
    producto_id = 65

    # 1. Stock actual en tabla productos
    producto = db.session.query(Producto).filter(Producto.id == producto_id).first()
    print("[INVENTARIO]")
    print(f"Producto: {producto.sku} - {producto.nombre}")
    print(f"Stock actual en tabla productos: {producto.stock_actual}")
    print()

    # 2. Analizar lotes FIFO
    lotes = (
        db.session.query(TrazabilidadLotesFifo)
        .filter(TrazabilidadLotesFifo.producto_id == producto_id)
        .all()
    )

    print("[LOTES FIFO]")
    total_cantidad_inicial = 0
    total_cantidad_distribuida = 0
    total_cantidad_disponible = 0

    for lote in lotes:
        print(f"\n{lote.numero_lote}:")
        print(f"  Cantidad inicial: {lote.cantidad_inicial}")
        print(f"  Cantidad distribuida: {lote.cantidad_distribuida}")
        print(f"  Cantidad disponible: {lote.cantidad_disponible}")

        total_cantidad_inicial += float(lote.cantidad_inicial)
        total_cantidad_distribuida += float(lote.cantidad_distribuida)
        total_cantidad_disponible += float(lote.cantidad_disponible)

    print(f"\nTOTAL LOTES:")
    print(f"  Total cantidad inicial: {total_cantidad_inicial}")
    print(f"  Total cantidad distribuida: {total_cantidad_distribuida}")
    print(f"  Total cantidad disponible: {total_cantidad_disponible}")
    print(
        f"  Suma (inicial - distribuida): {total_cantidad_inicial - total_cantidad_distribuida}"
    )
    print()

    # 3. Verificar distribuciones
    distribuciones = (
        db.session.query(DistribucionSalidasLote)
        .join(
            RequisicionDetalle,
            DistribucionSalidasLote.requisicion_detalle_id == RequisicionDetalle.id,
        )
        .filter(RequisicionDetalle.producto_id == producto_id)
        .all()
    )

    total_distribuido = sum(float(d.cantidad_asignada) for d in distribuciones)

    print("[DISTRIBUCIONES DE SALIDA]")
    print(f"Total salidas distribuidas: {total_distribuido}")
    print(f"Numero de registros: {len(distribuciones)}")
    print()

    # 4. Verificar requisiciones
    requisiciones = (
        db.session.query(RequisicionDetalle)
        .filter(RequisicionDetalle.producto_id == producto_id)
        .all()
    )

    total_cantidad_solicitada = sum(float(r.cantidad_solicitada) for r in requisiciones)
    total_cantidad_entregada = sum(
        float(r.cantidad_entregada) if r.cantidad_entregada else 0
        for r in requisiciones
    )

    print("[REQUISICIONES]")
    print(f"Total cantidad solicitada: {total_cantidad_solicitada}")
    print(f"Total cantidad entregada: {total_cantidad_entregada}")
    print(f"Numero de detalles: {len(requisiciones)}")
    print()

    # 5. Analisis de discrepancia
    print("[ANALISIS DE DISCREPANCIA]")
    stock_actual = float(producto.stock_actual)
    print(f"Stock en productos: {stock_actual}")
    print(f"Stock en trazabilidad (disponible): {total_cantidad_disponible}")
    diferencia = stock_actual - total_cantidad_disponible
    print(f"DIFERENCIA: {diferencia}")
    print()

    # Verificar si hay salidas sin distribuir
    print("[VERIFICACION ADICIONAL]")
    print(f"Total salidas distribuidas: {total_distribuido}")
    print(f"Total cantidad solicitada en requisiciones: {total_cantidad_solicitada}")
    print(f"Diferencia: {total_cantidad_solicitada - total_distribuido}")

    print("\n[EXPLICACION]")
    if diferencia > 0:
        print(
            f"Hay {diferencia} unidades en inventario que NO estan en trazabilidad FIFO"
        )
        print("POSIBLES CAUSAS:")
        print("1. Entrada de stock sin crear registro en trazabilidad_lotes_fifo")
        print("2. Ajuste manual de inventario que no fue registrado")
        print("3. Diferencia de inventario fisica vs. sistema")
    elif diferencia < 0:
        print(f"Hay {abs(diferencia)} unidades faltantes en trazabilidad")
        print("POSIBLES CAUSAS:")
        print("1. Salida no registrada en distribucion_salidas_lote")
        print("2. Error en calculo de cantidad_disponible")
    else:
        print("Los datos estan sincronizados correctamente")
