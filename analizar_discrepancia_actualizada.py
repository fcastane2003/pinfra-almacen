#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from app import app, db
from src.models.compras import OrdenCompra, Factura

app.app_context().push()

print("=" * 70)
print("ANÁLISIS DE DISCREPANCIA: ÓRDENES vs FACTURAS")
print("=" * 70)

# Órdenes de Compra
ordenes = OrdenCompra.query.all()
print(f"\nÓRDENES DE COMPRA: {len(ordenes)} registros")
print("-" * 70)

total_ordenes = 0
for o in ordenes:
    total_con_iva = getattr(o, "total_con_iva", None)
    total = getattr(o, "total", None)
    valor_final = total_con_iva if total_con_iva else total
    total_ordenes += total_con_iva or total or 0
    print(f"  ID: {o.id} | Total: ${total:,.2f} | Con IVA: ${total_con_iva or 0:,.2f}")

print(f"\nTOTAL ÓRDENES: ${total_ordenes:,.2f}")

# Facturas
facturas = Factura.query.all()
print(f"\nFACTURAS: {len(facturas)} registros")
print("-" * 70)

total_facturas = 0
for f in facturas:
    total_con_iva = getattr(f, "total_con_iva", None)
    total = getattr(f, "total", None)
    valor_final = total_con_iva if total_con_iva else total
    total_facturas += total_con_iva or total or 0
    print(f"  ID: {f.id} | Total: ${total:,.2f} | Con IVA: ${total_con_iva or 0:,.2f}")

print(f"\nTOTAL FACTURAS: ${total_facturas:,.2f}")

print("\n" + "=" * 70)
print(f"DIFERENCIA: ${(total_ordenes - total_facturas):,.2f}")
print("=" * 70)
