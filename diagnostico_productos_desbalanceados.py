#!/usr/bin/env python3
"""Diagnóstico detallado de los 26 productos aún desbalanceados"""

import json
from app import db, app
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo

# Leer las discrepancias registradas
with open("discrepancias_productos.json") as f:
    all_data = json.load(f)

# Buscar cuáles siguen siendo desbalanceados
print("ANALIZANDO PRODUCTOS DESBALANCEADOS (POST LOTE CREATION)...")
print("=" * 80)

with app.app_context():
    desbalanceados = []

    for prod_data in all_data:
        prod = Producto.query.get(prod_data["id"])
        if not prod:
            continue

        # Calcular stock esperado (actual - lo que debería estar disponible en FIFO)
        stock_actual = prod.stock_actual or 0

        # Obtener todos los lotes y su disponible
        lotes = TrazabilidadLotesFifo.query.filter_by(producto_id=prod.id).all()

        total_disponible = sum(l.cantidad_disponible for l in lotes)

        diferencia = stock_actual - total_disponible

        if abs(diferencia) > 0.01:  # Más de 0.01 unidades de discrepancia
            desbalanceados.append(
                {
                    "id": prod.id,
                    "sku": prod.sku,
                    "nombre": prod.nombre[:50],
                    "stock_actual": stock_actual,
                    "total_disponible_fifo": total_disponible,
                    "diferencia": diferencia,
                    "num_lotes": len(lotes),
                }
            )

    # Ordenar por diferencia (más críticos primero)
    desbalanceados.sort(key=lambda x: abs(x["diferencia"]), reverse=True)

    print(f"\nTOTAL DESBALANCEADOS: {len(desbalanceados)}\n")

    for i, prod in enumerate(desbalanceados, 1):
        signo = "+" if prod["diferencia"] > 0 else ""
        print(
            f"{i:2d}. {prod['sku']:<12} {prod['nombre']:<45} | Stock:{prod['stock_actual']:>7.0f} | FIFO:{prod['total_disponible_fifo']:>7.0f} | Dif:{signo}{prod['diferencia']:>7.0f} | Lotes:{prod['num_lotes']}"
        )

    print("\n" + "=" * 80)
    print(f"ESTADÍSTICAS:")
    print(
        f"  Positivas (inventario > FIFO): {sum(1 for p in desbalanceados if p['diferencia'] > 0)}"
    )
    print(
        f"  Negativas (inventario < FIFO): {sum(1 for p in desbalanceados if p['diferencia'] < 0)}"
    )
    print(
        f"  Total unidades en discrepancia: {sum(abs(p['diferencia']) for p in desbalanceados):.0f}"
    )

    # Guardar para análisis
    with open("desbalanceados_actualizado.json", "w") as f:
        json.dump(desbalanceados, f, indent=2, default=str)

    print(f"\n[OK] Guardado: desbalanceados_actualizado.json")
