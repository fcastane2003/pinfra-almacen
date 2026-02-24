#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para ajustar el stock_actual de productos basado en transferencias de detalles
realizadas en órdenes de compra y requisiciones.
"""

import sys
import logging
from datetime import datetime

# Configurar logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Agregar el directorio raiz al path
sys.path.insert(0, "/".join(__file__.split("/")[:-1]))

from app import create_app, db
from src.models.inventario import Producto


def main():
    """Ajustar stock de productos basado en transferencias previas"""

    print("\n" + "=" * 80)
    print("AJUSTE DE STOCK ACTUAL DE PRODUCTOS")
    print("=" * 80 + "\n")

    # Crear app context
    app = create_app()

    with app.app_context():
        try:
            # Mapeo de transferencias y cantidades movidas
            transferencias = {
                76: (-70, 72),  # PROD-076: -70 unidades, destino PROD-072
                77: (-8, 47),  # PROD-077: -8 unidades, destino PROD-047
                75: (0, 8),  # PROD-075: sin cambios
            }

            print("TRANSFERENCIAS A APLICAR:")
            print("-" * 80)

            for prod_id_origen, (
                cantidad_origen,
                prod_id_destino,
            ) in transferencias.items():
                prod_origen = Producto.query.filter_by(id=prod_id_origen).first()
                prod_destino = Producto.query.filter_by(id=prod_id_destino).first()

                if not prod_origen or not prod_destino:
                    print(
                        f"ERROR: No se encontró producto {prod_id_origen} o {prod_id_destino}"
                    )
                    continue

                cantidad_positiva = abs(cantidad_origen)

                print(f"\n{prod_origen.sku} → {prod_destino.sku}")
                print(f"  Cantidad a transferir: {cantidad_positiva} unidades")
                print(
                    f"  Stock actual {prod_origen.sku}: {float(prod_origen.stock_actual)}"
                )
                print(
                    f"  Stock actual {prod_destino.sku}: {float(prod_destino.stock_actual)}"
                )

            print("\n" + "=" * 80)
            print("APLICANDO CAMBIOS DE STOCK")
            print("=" * 80 + "\n")

            # Aplicar cambios
            for prod_id_origen, (
                cantidad_origen,
                prod_id_destino,
            ) in transferencias.items():
                prod_origen = Producto.query.filter_by(id=prod_id_origen).first()
                prod_destino = Producto.query.filter_by(id=prod_id_destino).first()

                if not prod_origen or not prod_destino:
                    continue

                cantidad_positiva = abs(cantidad_origen)

                # Restar del producto origen
                prod_origen.stock_actual = (
                    float(prod_origen.stock_actual) - cantidad_positiva
                )

                # Sumar al producto destino
                prod_destino.stock_actual = (
                    float(prod_destino.stock_actual) + cantidad_positiva
                )

                print(f"✓ {prod_origen.sku}")
                print(
                    f"    Antes: {float(prod_origen.stock_actual) + cantidad_positiva} → Después: {float(prod_origen.stock_actual)}"
                )
                print(f"✓ {prod_destino.sku}")
                print(
                    f"    Antes: {float(prod_destino.stock_actual) - cantidad_positiva} → Después: {float(prod_destino.stock_actual)}"
                )

            # Guardar cambios
            print("\n" + "=" * 80)
            print("GUARDANDO CAMBIOS EN BASE DE DATOS")
            print("=" * 80)

            db.session.commit()

            print("\n✅ Stock actualizado exitosamente\n")

            # Mostrar resumen final
            print("=" * 80)
            print("RESUMEN FINAL DE STOCK")
            print("=" * 80 + "\n")

            skus = [
                "PROD-075",
                "PROD-076",
                "PROD-077",
                "PROD-008",
                "PROD-072",
                "PROD-047",
            ]
            for sku in skus:
                prod = Producto.query.filter_by(sku=sku).first()
                if prod:
                    print(f"{prod.sku} - {prod.nombre}")
                    print(f"  Stock Actual: {float(prod.stock_actual)}")

            print("\n" + "=" * 80)

        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            logger.exception("Error durante ajuste de stock")
            db.session.rollback()
            return 1

    return 0


if __name__ == "__main__":
    exit(main())
