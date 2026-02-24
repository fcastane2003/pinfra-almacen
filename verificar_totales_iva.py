#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from app import app, db
from src.models.compras import OrdenCompra, Factura

app.app_context().push()

print("=" * 70)
print("ANÁLISIS DETALLADO ORDEN vs ORDEN CON IVA")
print("=" * 70)

ordenes = OrdenCompra.query.all()
print(f"\nÓRDENES: {len(ordenes)} registros")
print("-" * 70)

total_sin_iva = 0
total_con_iva = 0
for o in ordenes:
    sin_iva = float(o.total or 0)
    con_iva = sin_iva * 1.16
    total_sin_iva += sin_iva
    total_con_iva += con_iva
    print(
        f"Orden {o.numero:20} | Sin IVA: ${sin_iva:12,.2f} | Con IVA: ${con_iva:12,.2f}"
    )

print("-" * 70)
print(f"TOTAL SIN IVA: ${total_sin_iva:,.2f}")
print(f"TOTAL CON IVA: ${total_con_iva:,.2f}")

print("\n" + "=" * 70)
print("ANÁLISIS FACTURAS")
print("=" * 70)

facturas = Factura.query.all()
print(f"\nFACTURAS: {len(facturas)} registros")
print("-" * 70)

total_sin_iva = 0
total_con_iva = 0
for f in facturas:
    sin_iva = float(f.total or 0)
    con_iva = sin_iva * 1.16
    total_sin_iva += sin_iva
    total_con_iva += con_iva
    print(
        f"Factura {f.numero_factura:20} | Sin IVA: ${sin_iva:12,.2f} | Con IVA: ${con_iva:12,.2f}"
    )

print("-" * 70)
print(f"TOTAL SIN IVA: ${total_sin_iva:,.2f}")
print(f"TOTAL CON IVA: ${total_con_iva:,.2f}")
