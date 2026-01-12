#!/usr/bin/env python
# coding: utf-8
import sys

sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
import logging

logging.getLogger("flask").setLevel(logging.CRITICAL)
logging.getLogger("werkzeug").setLevel(logging.CRITICAL)
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)

from app import create_app, db
from src.models import OrdenCompra, Factura

app = create_app()
with app.app_context():
    print("\n" + "=" * 100)
    print(" VERIFICACION POST-ELIMINACION")
    print("=" * 100 + "\n")

    # Verificar OC-926
    orden = OrdenCompra.query.filter_by(numero="OC-926").first()
    if orden:
        print(f"[OK] OC-926 INTACTA")
        print(f"  - Número: {orden.numero}")
        print(f"  - Estado: {orden.estado}")
        print(f"  - Total: ${orden.total:,.2f}")
        print(f"  - Proveedor ID: {orden.proveedor_id}")
    else:
        print("[ERROR] OC-926 NO EXISTE!")
        sys.exit(1)

    # Verificar que FAC-20260112-001 fue eliminada
    factura = Factura.query.filter_by(numero_factura="FAC-20260112-001").first()
    if not factura:
        print(f"\n[OK] FAC-20260112-001 ELIMINADA CORRECTAMENTE")
    else:
        print(f"\n[ERROR] FAC-20260112-001 AUN EXISTE!")
        sys.exit(1)

    # Contar total de facturas
    total_facturas = db.session.query(Factura).count()
    print(f"\n[INFO] Total de facturas en base de datos: {total_facturas}")
    print("\n" + "=" * 100)
    print(" MIGRACION EXITOSA - Factura eliminada, Orden de Compra intacta")
    print("=" * 100 + "\n")
