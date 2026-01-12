#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simple para habilitar OC-926 sin depender de app.py
Cambia el estado de la orden de compra a 'Recibida'
"""

import sys
import os
from pathlib import Path

# Agregar directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent))

# Importar directamente desde la configuración
from config import Config
from src.models import db, OrdenCompra
from flask import Flask


def main():
    print("=" * 100)
    print(" HABILITANDO OC-926 PARA CREAR FACTURA")
    print("=" * 100)
    print()

    # Crear app minimalista
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Inicializar db con la app
    db.init_app(app)

    with app.app_context():
        try:
            # Buscar OC-926
            orden = OrdenCompra.query.filter_by(numero="OC-926").first()

            if not orden:
                print("[ERROR] OC-926 no encontrada en la base de datos")
                sys.exit(1)

            print(f"[OK] OC-926 encontrada")
            print(f"  - Número: {orden.numero}")
            print(f"  - Estado actual: {orden.estado}")
            print(f"  - Total: ${orden.total:,.2f}")
            print()

            # Cambiar estado
            estado_anterior = orden.estado
            orden.estado = "Recibida"
            db.session.commit()

            print(f"[OK] OC-926 habilitada correctamente")
            print(f"  - Estado anterior: {estado_anterior}")
            print(f"  - Nuevo estado: {orden.estado}")
            print()
            print("[INFO] Ahora puedes crear la factura para OC-926")
            print()
            print("=" * 100)
            print(" OPERACION EXITOSA")
            print("=" * 100)

        except Exception as e:
            print(f"[ERROR] {str(e)}")
            import traceback

            traceback.print_exc()
            sys.exit(1)


if __name__ == "__main__":
    main()
