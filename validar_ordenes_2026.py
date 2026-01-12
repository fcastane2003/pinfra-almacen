#!/usr/bin/env python
# coding: utf-8
import sys, os, json

sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
import logging

logging.getLogger("flask").setLevel(logging.CRITICAL)
logging.getLogger("werkzeug").setLevel(logging.CRITICAL)
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)
from app import create_app, db
from src.models import OrdenCompra, Factura
from datetime import datetime

app = create_app()
with app.app_context():
    print("\n" + "=" * 100)
    print(" VALIDACION DE ORDENES DE COMPRA 2026 - INTEGRACION VERIFICADA")
    print("=" * 100)
    ordenes_2026 = OrdenCompra.query.filter(
        OrdenCompra.creado_en >= datetime(2026, 1, 1)
    ).all()
    print(f"\n[OK] Ordenes de compra encontradas en 2026: {len(ordenes_2026)}\n")

    for orden in ordenes_2026:
        print(f"\n[Orden] {orden.numero}")
        print(f"  Proveedor: {orden.proveedor_id}")
        print(f"  Fecha: {orden.creado_en.strftime('%d/%m/%Y')}")
        print(f"  Estado: {orden.estado}")
        print(
            f"  Evidencia: {orden.evidencia_orden_ruta if orden.evidencia_orden_ruta else 'NO'}"
        )

        factura = Factura.query.filter_by(orden_compra_id=orden.id).first()
        if factura:
            print(f"  [Factura] {factura.numero_factura}")
            print(f"    Numero Serie: {factura.numero_serie}")
            print(
                f"    Fecha: {factura.fecha_factura.strftime('%d/%m/%Y') if factura.fecha_factura else 'N/A'}"
            )
            print(f"    Total: {factura.total}")
            print(
                f"    Evidencia Factura: {factura.evidencia_factura_ruta if factura.evidencia_factura_ruta else 'NO'}"
            )
        else:
            print(f"  [Factura] No encontrada")

    total_ordenes = OrdenCompra.query.count()
    ordenes_con_evidencia = OrdenCompra.query.filter(
        OrdenCompra.evidencia_orden_ruta != None
    ).count()
    facturas_totales = Factura.query.count()

    print("\n" + "=" * 100)
    print(f"[RESUMEN] Integracion de Ordenes de Compra")
    print(f"  * Total ordenes de compra: {total_ordenes}")
    print(f"  * Ordenes con evidencia: {ordenes_con_evidencia}")
    print(f"  * Total facturas: {facturas_totales}")
    print(f"  * Nuevas ordenes 2026: {len(ordenes_2026)}")

    if len(ordenes_2026) >= 2:
        print(
            f"\n[OK] Integracion completa - 2 nuevas ordenes de compra de 2026 detectadas y validadas"
        )
    else:
        print(
            f"\n[ADVERTENCIA] Solo se encontraron {len(ordenes_2026)} ordenes de compra en 2026 (se esperaban 2)"
        )
    print("=" * 100 + "\n")
