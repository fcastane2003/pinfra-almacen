#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para habilitar OC-926 apuntando directamente a almacen_pinfra.db
Cambia el estado de la orden de compra a 'Recibida'
"""

import sys
import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Agregar directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

from src.models import OrdenCompra


def main():
    print("=" * 100)
    print(" HABILITANDO OC-926 PARA CREAR FACTURA")
    print("=" * 100)
    print()

    # Usar la base de datos correcta
    db_path = Path(__file__).parent / "instance" / "almacen_pinfra.db"
    connection_string = f"sqlite:///{db_path}"

    print(f"[INFO] Conectando a base de datos: {db_path}")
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
        print(f"  - Estado actual: {orden.estado}")
        print(f"  - Total: ${orden.total:,.2f}")
        print()

        # Cambiar estado
        estado_anterior = orden.estado
        orden.estado = "Recibida"
        session.commit()

        print(f"[OK] OC-926 habilitada correctamente")
        print(f"  - Estado anterior: {estado_anterior}")
        print(f"  - Nuevo estado: {orden.estado}")
        print()
        print("[INFO] Ahora puedes crear la factura para OC-926")
        print()
        print("=" * 100)
        print(" OPERACION EXITOSA")
        print("=" * 100)

        session.close()

    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
