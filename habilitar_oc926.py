#!/usr/bin/env python
# coding: utf-8
import sys

sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
import logging

logging.getLogger("flask").setLevel(logging.CRITICAL)
logging.getLogger("werkzeug").setLevel(logging.CRITICAL)
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)

from app import create_app, db
from src.models import OrdenCompra

app = create_app()
with app.app_context():
    print("\n" + "=" * 100)
    print(" HABILITAR ORDEN DE COMPRA OC-926 PARA CREAR FACTURA")
    print("=" * 100 + "\n")

    # Buscar OC-926
    orden = OrdenCompra.query.filter_by(numero="OC-926").first()

    if not orden:
        print("[ERROR] OC-926 no encontrada")
        sys.exit(1)

    print(f"[INFO] Estado actual de OC-926: {orden.estado}")
    print(f"  - Número: {orden.numero}")
    print(f"  - Proveedor ID: {orden.proveedor_id}")
    print(f"  - Total: ${orden.total:,.2f}")
    print(f"  - Estado actual: {orden.estado}")

    # Cambiar estado a 'Recibida' para permitir crear facturas
    print(f"\n[INFO] Cambiando estado de '{orden.estado}' a 'Recibida'...")
    orden.estado = "Recibida"

    db.session.commit()

    print(f"[OK] OC-926 habilitada correctamente")
    print(f"  - Nuevo estado: {orden.estado}")
    print(f"\n[INFO] Ahora puedes crear la factura para OC-926")
    print("\n" + "=" * 100)
