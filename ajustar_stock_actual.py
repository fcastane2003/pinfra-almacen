#!/usr/bin/env python3
"""Ajustar stock_actual al valor correcto basado en FIFO disponible"""

from app import app, db
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
import json

with open("desbalanceados_actualizado.json") as f:
    desbalanceados = json.load(f)

print("\nAJUSTANDO STOCK_ACTUAL PARA PRODUCTOS DESBALANCEADOS...")
print("=" * 80)

with app.app_context():
    ajustes_realizados = 0
    ajustes_error = 0

    for i, prod_data in enumerate(desbalanceados, 1):
        try:
            prod = Producto.query.get(prod_data["id"])
            if not prod:
                print(f"  [{i}] ERROR: Producto ID {prod_data['id']} no encontrado")
                ajustes_error += 1
                continue

            stock_anterior = prod.stock_actual or 0
            nuevo_stock = float(prod_data["total_disponible_fifo"])

            prod.stock_actual = nuevo_stock
            db.session.flush()

            ajustes_realizados += 1
            print(
                f"  [{i}] {prod_data['sku']:<12} | {stock_anterior:>7.0f} -> {nuevo_stock:>7.0f} unidades"
            )

        except Exception as e:
            ajustes_error += 1
            print(f"  [{i}] ERROR {prod_data['sku']}: {str(e)[:60]}")

    db.session.commit()

    print(f"\n[RESULTADO]")
    print(f"  Stock actualizados: {ajustes_realizados}")
    print(f"  Errores: {ajustes_error}")
    print(
        f"\n¡IMPORTANTE! Se ajustaron {ajustes_realizados} productos para que su stock_actual coincida con FIFO disponible"
    )
