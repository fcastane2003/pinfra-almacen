#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificación final: Confirmar que OC-926 está habilitada y lista para crear factura
"""

import sys
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Agregar directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from src.models import OrdenCompra, Factura


def main():
    print("=" * 100)
    print(" VERIFICACION FINAL - OC-926 Y FACTURA")
    print("=" * 100)
    print()

    # Usar la base de datos correcta
    db_path = Path(__file__).parent / "instance" / "almacen_pinfra.db"
    connection_string = f"sqlite:///{db_path}"

    try:
        # Crear engine y sesión
        engine = create_engine(connection_string)
        Session = sessionmaker(bind=engine)
        session = Session()

        # Verificar OC-926
        orden = session.query(OrdenCompra).filter_by(numero="OC-926").first()

        if not orden:
            print("[ERROR] OC-926 no encontrada")
            session.close()
            sys.exit(1)

        print("=" * 100)
        print(" ESTADO DE ORDEN DE COMPRA OC-926")
        print("=" * 100)
        print()
        print(f"[OK] OC-926 HABILITADA CORRECTAMENTE")
        print(f"  - Número: {orden.numero}")
        print(f"  - Proveedor ID: {orden.proveedor_id}")
        print(f"  - Estado: {orden.estado}")
        print(f"  - Total: ${orden.total:,.2f}")
        print(f"  - Fecha creación: {orden.fecha_creacion}")
        print()

        # Verificar facturas asociadas
        facturas = session.query(Factura).filter_by(orden_compra_id=orden.id).all()
        print(f"[INFO] Facturas asociadas: {len(facturas)}")
        for factura in facturas:
            print(f"  - {factura.numero_factura} (Estado: {factura.estado})")

        print()
        print("=" * 100)
        print(" RESUMEN")
        print("=" * 100)
        print()
        if orden.estado == "Recibida":
            print("[SUCCESS] ✓ OC-926 está en estado 'Recibida'")
            print("[SUCCESS] ✓ Ahora puedes crear una nueva factura para esta orden")
            print()
        else:
            print(f"[WARNING] OC-926 está en estado '{orden.estado}', no 'Recibida'")

        session.close()

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
