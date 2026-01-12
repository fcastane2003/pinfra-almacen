#!/usr/bin/env python
# coding: utf-8
import sys, os

sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
import logging

logging.getLogger("flask").setLevel(logging.CRITICAL)
logging.getLogger("werkzeug").setLevel(logging.CRITICAL)
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)

from app import create_app, db
from src.models import Factura, OrdenCompra

app = create_app()
with app.app_context():
    print("\n" + "=" * 100)
    print(" ELIMINAR FACTURA FAC-20260112-001")
    print("=" * 100 + "\n")

    # Buscar la factura
    factura = Factura.query.filter_by(numero_factura="FAC-20260112-001").first()

    if not factura:
        print("[ERROR] Factura FAC-20260112-001 no encontrada en la base de datos")
        sys.exit(1)

    # Obtener datos de la factura antes de eliminar
    orden = OrdenCompra.query.get(factura.orden_compra_id)
    print(f"[INFO] Factura encontrada:")
    print(f"  - Número: {factura.numero_factura}")
    print(f"  - Número Serie: {factura.numero_serie}")
    print(f"  - Total: {factura.total}")
    print(f"  - Orden de Compra asociada: {orden.numero}")
    print(f"  - Estado Orden: {orden.estado}")

    # Eliminar la factura
    db.session.delete(factura)
    db.session.commit()

    print(f"\n[OK] Factura FAC-20260112-001 ELIMINADA exitosamente")
    print(f"[OK] Orden de Compra {orden.numero} se mantiene intacta")
    print(f"\n[INFO] Ahora puedes crear la nueva factura con los datos correctos\n")
