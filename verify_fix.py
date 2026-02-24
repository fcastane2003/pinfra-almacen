#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificar si el endpoint devuelve la estructura correcta."""
import sys
import os

sys.path.insert(0, os.path.abspath("."))

from app import app, db
from src.models.compras import OrdenCompra
import json

print("\n" + "=" * 60)
print("VERIFICACION DE ESTRUCTURA DEL ENDPOINT")
print("=" * 60)

with app.app_context():
    ordenes = OrdenCompra.query.limit(3).all()

    if not ordenes:
        print("\n[ERROR] No hay ordenes en la BD")
        sys.exit(1)

    print(f"\n[OK] Encontradas {len(ordenes)} ordenes")

    for i, o in enumerate(ordenes, 1):
        print(f"\n--- Orden #{i} (ID: {o.id}, Numero: {o.numero}) ---")
        print(f"Total BD (sin IVA): ${float(o.total):.2f}")

        # Estructura que DEBERIA retornar el endpoint
        response_data = {
            "subtotal": float(o.total) if o.total else 0.0,
            "iva": (float(o.total) * 0.16) if o.total else 0.0,
            "total": float(o.total) if o.total else 0.0,
            "total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,
        }

        print(f"\nJSON endpoint DEBE retornar:")
        print(json.dumps(response_data, indent=2))

    # Sumatorias con todas las ordenes
    print(f"\n{'-'*60}")
    print("VERIFICACION DE SUMATORIAS (TODAS LAS ORDENES)")
    print(f"{'-'*60}")

    total_ordenes = OrdenCompra.query.count()
    all_ordenes = OrdenCompra.query.all()
    total_sin_iva = sum(float(o.total) for o in all_ordenes if o.total)
    total_con_iva = total_sin_iva * 1.16

    print(f"Total de ordenes en BD: {total_ordenes}")
    print(f"Total (sin IVA): ${total_sin_iva:.2f}")
    print(f"Total con IVA (16%): ${total_con_iva:.2f}")
    print(f"IVA calculado: ${total_con_iva - total_sin_iva:.2f}")

    # Verificacion matematica
    print(f"\n{'-'*60}")
    print("VERIFICACION MATEMATICA")
    print(f"{'-'*60}")
    expected = 171686.65  # El valor que sale en "Facturas"

    if abs(total_con_iva - expected) < 0.01:
        print(f"[OK] CORRECTO: ${total_con_iva:.2f} = ${expected:.2f}")
    else:
        print(f"[ERROR] INCORRECTO: ${total_con_iva:.2f} != ${expected:.2f}")

    # Verificar lo que reporte muestra ($199,156.51)
    wrong_display = 171686.65 * 1.16
    print(f"\nValor INCORRECTO en reporte actual: ${wrong_display:.2f}")
    print(f"Esto es: ${total_con_iva:.2f} x 1.16 = {wrong_display:.2f} (DOUBLE IVA)")

    print(f"\n{'='*60}")
    print("[OK] Script completado correctamente")
    print(f"{'='*60}\n")
