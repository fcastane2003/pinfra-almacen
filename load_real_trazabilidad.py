#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from datetime import datetime
from app import app, db
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.models.compras import OrdenCompra, Factura

with app.app_context():
    print("\n" + "=" * 80)
    print("GENERANDO TRAZABILIDAD REAL DESDE ORDENES DE COMPRA")
    print("=" * 80)

    # Limpiar pruebas
    print("\n[1] Limpiando datos de prueba...")
    prueba_count = TrazabilidadLotesFifo.query.filter(
        TrazabilidadLotesFifo.numero_lote.like("LOTE-%")
    ).count()

    if prueba_count > 0:
        TrazabilidadLotesFifo.query.filter(
            TrazabilidadLotesFifo.numero_lote.like("LOTE-%")
        ).delete()
        db.session.commit()
        print(f"    Eliminados {prueba_count} lotes de prueba")

    # Obtener OCs reales
    print("\n[2] Obteniendo ordenes de compra reales...")
    ocs_reales = (
        db.session.query(OrdenCompra)
        .filter(
            OrdenCompra.id.in_(db.session.query(Factura.orden_compra_id).distinct())
        )
        .all()
    )

    print(f"    Encontradas {len(ocs_reales)} ordenes")

    # Crear trazabilidad
    lotes_creados = 0
    for oc in ocs_reales:
        factura = Factura.query.filter_by(orden_compra_id=oc.id).first()

        if not oc.detalles:
            continue

        print(f"\n   OC: {oc.numero} | Factura: {factura.numero_factura}")

        for detalle in oc.detalles:
            producto = detalle.producto
            cantidad = float(detalle.cantidad)

            lote = TrazabilidadLotesFifo(
                producto_id=producto.id,
                orden_compra_id=oc.id,
                numero_lote=f"{oc.numero}",
                cantidad_inicial=cantidad,
                cantidad_disponible=cantidad,
                cantidad_distribuida=0,
                fecha_entrada=oc.fecha_creacion or datetime.now(),
                proveedor_id=oc.proveedor_id,
                estado="Disponible",
            )

            db.session.add(lote)
            lotes_creados += 1
            print(f"      {producto.nombre}: {cantidad} unidades")

    db.session.commit()

    print(f"\n[OK] Total lotes creados: {lotes_creados}")
    print(f"[OK] Total en BD: {TrazabilidadLotesFifo.query.count()}")
    print("\n" + "=" * 80)
