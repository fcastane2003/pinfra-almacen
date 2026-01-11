#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Análisis detallado del problema de FAC-INICIAL"""

from app import create_app
from src.models.compras import Factura, FacturaDetalle

app = create_app()

with app.app_context():
    print("\n" + "=" * 120)
    print("ANALISIS DEL PROBLEMA: FAC-INICIAL")
    print("=" * 120)

    # Obtener FAC-INICIAL
    fac_inicial = Factura.query.filter_by(numero_factura="FAC-INICIAL").first()

    if fac_inicial:
        print(f"\nFactura encontrada: {fac_inicial.numero_factura}")
        print(f"ID: {fac_inicial.id}")
        print(f"Estado ACTUAL: {fac_inicial.estado}")
        print(f"Procesada Inventario: {fac_inicial.procesada_inventario}")
        print(f"Total detalles: {len(fac_inicial.detalles)}")

        print("\nESTADO DE DETALLES:")
        for i, det in enumerate(fac_inicial.detalles[:5], 1):
            estado_det = det.estado if hasattr(det, "estado") else "SIN_ATRIBUTO"
            print(
                f"  {i}. Producto {det.producto_id}: Estado='{estado_det}', Cantidad={det.cantidad}"
            )

        print(f"\n  ... ({len(fac_inicial.detalles) - 5} detalles más)")

        print("\nPROBLEMA IDENTIFICADO:")
        print("- FAC-INICIAL está en estado 'Pagada' en lugar de 'Completada'")
        print(
            "- Cuando una factura NO está 'Completada', el script de auditoría la ignora"
        )
        print("- Esto significa que NO se cuenta el inventario inicial (91 productos)")
        print("- Por eso muchos productos muestran 0 como inventario_inicial")

        print("\nSOLUCION:")
        print("1. Cambiar estado de FAC-INICIAL a 'Completada'")
        print("2. Procesar la factura para crear movimientos de inventario")
        print("3. Reejecutar auditoría para verificar que stock es correcto")

        print("\nESTADOS DE TODAS LAS FACTURAS:")
        todas_facturas = Factura.query.all()
        estados = {}
        for fac in todas_facturas:
            estado = fac.estado
            if estado not in estados:
                estados[estado] = []
            estados[estado].append(fac.numero_factura)

        for estado, facturas in sorted(estados.items()):
            print(f"  {estado}: {len(facturas)} facturas")
            for fac_num in facturas[:3]:
                print(f"    - {fac_num}")
            if len(facturas) > 3:
                print(f"    ... y {len(facturas) - 3} más")
    else:
        print("[ERROR] No se encontró FAC-INICIAL")
