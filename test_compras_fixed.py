#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Diagnostico local de la BD sin hacer HTTP requests
"""
import sys

sys.path.insert(0, ".")

from src.models.compras import OrdenCompra
from src.models.base import db
from app import create_app

app = create_app()

print("=" * 70)
print("DIAGNOSTICO LOCAL - SIN HTTP")
print("=" * 70)

with app.app_context():
    try:
        print("\n1. Intentando ejecutar la consulta de ordenes...")
        query = OrdenCompra.query
        pagination = query.order_by(OrdenCompra.fecha_creacion.desc()).paginate(
            page=1, per_page=10, error_out=False
        )

        print(f"   [OK] Consulta ejecutada correctamente")
        print(f"   - Total de ordenes: {pagination.total}")
        print(f"   - Paginas: {pagination.pages}")
        print(f"   - Ordenes en pagina: {len(pagination.items)}")

        # Intentar convertir a JSON
        print("\n2. Intentando construir respuesta JSON...")
        data_list = []
        for o in pagination.items:
            try:
                print(f"   - Procesando orden {o.numero}...")
                data = {
                    "id": o.id,
                    "numero": o.numero,
                    "proveedor_id": o.proveedor_id,
                    "proveedor": o.proveedor.nombre if o.proveedor else None,
                    "fecha": (
                        o.fecha_creacion.strftime("%d/%m/%Y")
                        if o.fecha_creacion
                        else ""
                    ),
                    "estado": o.estado,
                    "subtotal": float(o.total) if o.total else 0.0,
                    "iva": (float(o.total) * 0.16) if o.total else 0.0,
                    "total": (float(o.total) * 1.16) if o.total else 0.0,
                    "cantidad_detalles": len(o.detalles) if o.detalles else 0,
                }
                data_list.append(data)
                print(f"     [OK]: {o.numero}")
            except Exception as e:
                print(f"     [ERROR] en {o.numero}: {str(e)}")
                raise

        print(f"\n   [OK] Se construyeron {len(data_list)} registros correctamente")
        print("\n3. Primera orden (muestra):")
        if data_list:
            import json

            print(f"   {json.dumps(data_list[0], indent=2)}")

        print("\n[OK] TODO PARECE ESTAR BIEN - API deberia funcionar ahora")

    except Exception as e:
        print(f"   [ERROR] {str(e)}")
        import traceback

        traceback.print_exc()

print("\n" + "=" * 70)
