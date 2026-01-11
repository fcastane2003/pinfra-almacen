#!/usr/bin/env python3
# Quick verificacion de stock
import sys
from app import create_app
from src.models import db
from src.models.inventario import Producto
from src.models.compras import Factura

print("Iniciando analisis...")

app = create_app()

with app.app_context():
    print("Conexion BD OK")

    fac = Factura.query.filter_by(numero="FAC-INICIAL").first()
    if not fac:
        print("ERROR: FAC-INICIAL no encontrada")
        sys.exit(1)

    print(f"FAC-INICIAL encontrada")
    print(f"  ID: {fac.id}")
    print(f"  Estado: {fac.estado}")
    print(f"  Detalles: {len(fac.detalles)}")

    # Total en detalles
    total_det = sum(float(d.cantidad or 0) for d in fac.detalles)
    print(f"  Total cantidad detalles: {total_det}")

    # Stock en BD
    prods = Producto.query.all()
    total_stock = sum(float(p.stock_actual or 0) for p in prods)

    print(f"\nStock en BD:")
    print(f"  Productos: {len(prods)}")
    print(f"  Stock total: {total_stock}")
    print(f"  Ratio (stock/detalles): {total_stock/total_det:.2f}x")

    if total_stock / total_det > 1.5:
        print("\nADVERTENCIA: Stock parece estar DUPLICADO")
    elif total_stock / total_det >= 1.0:
        print("\nOK: Stock NO parece estar duplicado")
