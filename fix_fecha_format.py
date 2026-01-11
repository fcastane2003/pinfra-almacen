#!/usr/bin/env python3
"""
Corrige el formato de las fechas en ordenes_compra
El error es: ValueError: Invalid isoformat string: '2025-01-01T00:00:00'
SQLAlchemy no puede parsear ese formato - necesita ser datetime puro
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.models.base import db
from src.models.compras import OrdenCompra
from app import create_app
from datetime import datetime

app = create_app()

with app.app_context():
    print("=" * 70)
    print("CORRIGIENDO FECHAS EN ORDENES_COMPRA")
    print("=" * 70)

    # Obtener todas las órdenes
    ordenes = OrdenCompra.query.all()
    print(f"\nTotal de órdenes: {len(ordenes)}\n")

    fixed_count = 0
    error_count = 0

    for orden in ordenes:
        try:
            # Verificar cada fecha
            campos_fecha = [
                ("fecha_creacion", orden.fecha_creacion),
                ("fecha_estimada_entrega", orden.fecha_estimada_entrega),
                ("fecha_entrega_real", orden.fecha_entrega_real),
                ("fecha_aprobacion", orden.fecha_aprobacion),
            ]

            orden_fixed = False

            for nombre_campo, valor in campos_fecha:
                if valor is None:
                    continue

                # Si es string, intentar convertirlo
                if isinstance(valor, str):
                    print(
                        f"   🔧 Orden {orden.numero}: {nombre_campo} es STRING: '{valor}'"
                    )
                    try:
                        # Intentar parsear como ISO formato
                        if "T" in valor:
                            # Formato: 2025-01-01T00:00:00
                            fecha_obj = datetime.fromisoformat(
                                valor.replace("Z", "+00:00")
                            )
                        else:
                            # Formato: 2025-01-01
                            fecha_obj = datetime.fromisoformat(valor)

                        setattr(orden, nombre_campo, fecha_obj)
                        orden_fixed = True
                        print(f"      ✓ Convertido a: {fecha_obj}")
                    except Exception as e:
                        print(f"      ✗ Error al convertir: {e}")
                        error_count += 1

            if orden_fixed:
                fixed_count += 1
                print(f"   Guardando orden {orden.numero}...")
                db.session.add(orden)
                db.session.commit()

        except Exception as e:
            print(f"❌ Error procesando orden {orden.numero}: {e}")
            db.session.rollback()
            error_count += 1

    print("\n" + "=" * 70)
    print(f"RESULTADO: {fixed_count} órdenes corregidas, {error_count} errores")
    print("=" * 70)

    # Ahora intentar la query nuevamente
    print("\n🔄 Probando query de nuevas órdenes...")
    try:
        pagination = OrdenCompra.query.order_by(
            OrdenCompra.fecha_creacion.desc()
        ).paginate(page=1, per_page=10, error_out=False)
        print(f"✅ Query exitosa! Total de órdenes: {pagination.total}")
        for orden in pagination.items:
            print(f"   - {orden.numero}: {orden.estado}")
    except Exception as e:
        print(f"❌ Query falla: {e}")
