#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Simulacion de respuesta del endpoint."""
import sys
import os

sys.path.insert(0, os.path.abspath("."))

from app import app
from src.models.compras import OrdenCompra
import json

print("\n" + "=" * 60)
print("SIMULACION DE RESPUESTA DEL ENDPOINT")
print("=" * 60)

with app.app_context():
    all_ordenes = OrdenCompra.query.all()

    if not all_ordenes:
        print("[ERROR] No hay ordenes en BD")
        sys.exit(1)

    print(f"\n[OK] Encontradas {len(all_ordenes)} ordenes\n")

    # Generar respuesta segun el codigo actual del endpoint
    response_list = []
    for o in all_ordenes:
        response_list.append(
            {
                "id": o.id,
                "numero": o.numero,
                "subtotal": float(o.total) if o.total else 0.0,
                "iva": (float(o.total) * 0.16) if o.total else 0.0,
                "total": float(o.total) if o.total else 0.0,
                "total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,
            }
        )

    # Mostrar primeras 2
    print("Ejemplo de respuesta para 2 primeras ordenes:\n")
    for item in response_list[:2]:
        print(json.dumps(item, indent=2))
        print()

    # Calcular totales
    total_field_sum = sum(item["total"] for item in response_list)
    total_con_iva_sum = sum(item["total_con_iva"] for item in response_list)

    print(f"{'-'*60}")
    print("RESULTADO DE SUMAS")
    print(f"{'-'*60}")
    print(f"Suma de campo 'total' (sin IVA): ${total_field_sum:.2f}")
    print(f"Suma de campo 'total_con_iva' (con IVA): ${total_con_iva_sum:.2f}")
    print(f"\nValor esperado en reporte (Facturas): $171,686.65")
    print(f"Valor incorrecto mostrado actualmente: $199,156.51")

    if abs(total_con_iva_sum - 171686.65) < 0.01:
        print(f"\n[PERFECTO] El endpoint DEBE retornar $171,686.65")
        print(f"Si el reporte sigue mostrando $199,156.51, es un problema:")
        print(f"1. El frontend no esta usando el campo 'total_con_iva'")
        print(f"2. El servidor HTTP no tiene el codigo actualizado")
        print(f"3. El navegador tiene cache del JS antiguo")
    else:
        print(f"\n[ERROR] Totales no coinciden")

print(f"\n{'='*60}\n")
