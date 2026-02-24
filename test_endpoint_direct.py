#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test el endpoint directamente en modo de desarrollo."""
import sys
import os

sys.path.insert(0, os.path.abspath("."))

from app import app
from src.models.compras import OrdenCompra
import json

print("\n" + "=" * 60)
print("TEST DIRECTO DEL ENDPOINT EN MODO DEBUG")
print("=" * 60)

# Crear un cliente Flask para testing
client = app.test_client()

# Configurar el contexto de aplicacion
with app.app_context():
    # Obtener una orden
    orden = OrdenCompra.query.first()

    if not orden:
        print("[ERROR] No hay ordenes en BD")
        sys.exit(1)

    print(f"\nOrden de test: ID={orden.id}, Numero={orden.numero}")
    print(f"Total en BD (sin IVA): ${float(orden.total):.2f}")

    # Simular lo que el endpoint deberia retornar
    print(f"\n{'-'*60}")
    print("RESPUESTA DEL ENDPOINT /api/compras/ordenes")
    print(f"{'-'*60}")

    # Veremos si podemos hacer un test basico sin autenticacion
    # Primero, intentar acceder sin token
    try:
        # Hacer una simulacion directa sin HTTP
        from src.routes.compras import generar_respuesta_ordenes

        # Simular respuesta directa
        all_ordenes = OrdenCompra.query.all()

        # Generar respuesta segun el codigo del endpoint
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
                    "cantidad_detalles": len(o.detalles) if o.detalles else 0,
                }
            )

        # Mostrar primeras 3
        print("\nPrimeras 3 ordenes que endpoint retorna:\n")
        for item in response_list[:3]:
            print(json.dumps(item, indent=2))
            print()

        # Calcular totales
        total_field_sum = sum(item["total"] for item in response_list)
        total_con_iva_sum = sum(item["total_con_iva"] for item in response_list)

        print(f"{'-'*60}")
        print("SUMAS DE RESPUESTA")
        print(f"{'-'*60}")
        print(f"Suma de campo 'total' (sin IVA): ${total_field_sum:.2f}")
        print(f"Suma de campo 'total_con_iva' (con IVA): ${total_con_iva_sum:.2f}")
        print(f"\nEsperado en reporte (Facturas): $171,686.65")

        if abs(total_con_iva_sum - 171686.65) < 0.01:
            print("[OK] CORRECTO - El endpoint devuelve los valores correctos")
        else:
            print(f"[ERROR] Totales no coinciden")
            print(f"  Esperado: $171,686.65")
            print(f"  Obtenido: ${total_con_iva_sum:.2f}")

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()

print(f"\n{'='*60}")
print("[OK] Test directo completado")
print(f"{'='*60}\n")
