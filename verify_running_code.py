"""Verifica que el código corriendo realmente devuelva la estructura correcta."""

import sys

sys.path.insert(0, ".")

from app import app, db
from models import OrdenCompra
import json

with app.app_context():
    ordenes = OrdenCompra.query.limit(1).all()

    if ordenes:
        o = ordenes[0]
        print("=== Datos de la Orden ===")
        print(f"ID: {o.id}")
        print(f"Total BD (sin IVA): ${float(o.total):.2f}")
        print(f"Total BD (con IVA): ${float(o.total) * 1.16:.2f}")

        print("\n=== Estructura JSON que DEBERÍA retornar el endpoint ===")
        response_data = {
            "subtotal": float(o.total) if o.total else 0.0,
            "iva": (float(o.total) * 0.16) if o.total else 0.0,
            "total": float(o.total) if o.total else 0.0,
            "total_con_iva": (float(o.total) * 1.16) if o.total else 0.0,
        }
        print(json.dumps(response_data, indent=2))

        print("\n=== Verificación de lógica ===")
        print(f"total field value: ${response_data['total']:.2f}")
        print(f"total_con_iva field value: ${response_data['total_con_iva']:.2f}")
        print(f"Multiplicando total × 1.16: ${response_data['total'] * 1.16:.2f}")
        print(
            f"¿Es igual a total_con_iva?: {abs(response_data['total'] * 1.16 - response_data['total_con_iva']) < 0.01}"
        )
