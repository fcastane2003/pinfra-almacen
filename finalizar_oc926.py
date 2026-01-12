#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para cambiar OC-926 de "Recibida" a "Completada"
Después de que la factura FAC-AM154921 fue creada exitosamente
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
    print(" FINALIZANDO OC-926 - CAMBIAR ESTADO A COMPLETADA")
    print("=" * 100)
    print()

    # Usar la base de datos correcta
    db_path = Path(__file__).parent / "instance" / "almacen_pinfra.db"
    connection_string = f"sqlite:///{db_path}"

    print(f"[INFO] Conectando a base de datos: {db_path.name}")
    print()

    try:
        # Crear engine y sesión
        engine = create_engine(connection_string)
        Session = sessionmaker(bind=engine)
        session = Session()

        # Buscar OC-926
        orden = session.query(OrdenCompra).filter_by(numero="OC-926").first()

        if not orden:
            print("[ERROR] OC-926 no encontrada en la base de datos")
            session.close()
            sys.exit(1)

        print(f"[OK] OC-926 encontrada")
        print(f"  - Número: {orden.numero}")
        print(f"  - Proveedor: ID {orden.proveedor_id} (ASEO INDUSTRIAL MEXICANA)")
        print(f"  - Estado actual: {orden.estado}")
        print(f"  - Total: ${orden.total:,.2f}")
        print()

        # Verificar facturas asociadas
        facturas = session.query(Factura).filter_by(orden_compra_id=orden.id).all()
        print(f"[INFO] Facturas asociadas a OC-926: {len(facturas)}")
        for factura in facturas:
            print(f"  ✓ {factura.numero_factura}")
        print()

        # Cambiar estado
        estado_anterior = orden.estado
        orden.estado = "Completada"
        session.commit()

        print(f"[OK] OC-926 finalizada correctamente")
        print(f"  - Estado anterior: {estado_anterior}")
        print(f"  - Nuevo estado: {orden.estado}")
        print()
        print("=" * 100)
        print(" OPERACION EXITOSA")
        print("=" * 100)
        print()
        print(
            f"[SUCCESS] OC-926 está ahora en estado 'Completada' con factura FAC-AM154921"
        )

        session.close()

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
