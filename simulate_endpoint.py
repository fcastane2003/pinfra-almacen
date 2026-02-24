#!/usr/bin/env python3
"""Script para simular directamente lo que el endpoint /api/compras/ordenes devuelve."""

from app import create_app, db
from src.models.compras import OrdenCompra
import json

app = create_app()

with app.app_context():
    # Obtener primeras 3 órdenes
    ordenes = db.session.query(OrdenCompra).limit(3).all()

    print("\n" + "=" * 80)
    print("SIMULACIÓN DIRECTA DEL ENDPOINT /api/compras/ordenes")
    print("=" * 80)

    # Construir respuesta como lo hace el endpoint
    response_data = []

    for o in ordenes:
        order_dict = {
            "id": o.id,
            "numero": o.numero,
            "subtotal": float(o.total) if o.total else 0.0,
            "iva": (float(o.total) * 0.16) if o.total else 0.0,
            "total": float(o.total) if o.total else 0.0,  # ← Campo importante
            "total_con_iva": (
                (float(o.total) * 1.16) if o.total else 0.0
            ),  # ← Campo importante
        }
        response_data.append(order_dict)

    print("\nRespuesta JSON del endpoint (primeras 3 órdenes):")
    print(json.dumps(response_data, indent=2))

    print("\n" + "=" * 80)
    print("VERIFICACIÓN:")
    print("=" * 80)

    # Calcular totales como lo hace el frontend
    total_sin_iva = sum(o["total"] for o in response_data)
    total_con_iva = sum(o["total_con_iva"] for o in response_data)

    print(f"\nTotales calculados por el FRONTEND (usando campos del API):")
    print(f"  Sumando 'total': ${total_sin_iva:,.2f}")
    print(f"  Sumando 'total_con_iva': ${total_con_iva:,.2f}")

    # Lo que vemos en el reporte actualmente
    print(f"\nDatos del reporte actual (lo que VEMOS):")
    print(f"  Órdenes de Compra: $199,156.51")
    print(f"  Facturas: $171,686.65")

    print(f"\nSi el frontend aplicara IVA DOS VECES (BUG anterior):")
    print(f"  {total_sin_iva} * 1.16 = ${total_sin_iva * 1.16:,.2f}")

    print("\n" + "=" * 80)
    if total_con_iva == 171686.65:
        print(
            "✓ CORRECTO: El endpoint devuelve total_con_iva y el frontend lo usa bien"
        )
    elif total_sin_iva * 1.16 == 199156.51:
        print("✗ BUG ACTIVO: El API aún devuelve total ya multiplicado")
        print("   y el frontend lo multiplica OTRA VEZ")
    print("=" * 80 + "\n")
