#!/usr/bin/env python
"""
Script para corregir el stock_actual de los productos
debido al doble descuento realizado
"""

from app import db, create_app
from src.models.inventario import Producto

# Stock real que debe existir
stock_real = {
    "PROD-028": 38,  # Fabuloso
    "PROD-018": 50,  # Cloralex
    "PROD-068": 3,  # Pino del Bosque
    "PROD-037": 8,  # Guantes Rojo 8
    "PROD-016": 2,  # Cepillo pelo de camello (vidrios)
    "PROD-031": 78,  # Fibra Verde
    "PROD-043": 28,  # Jabon para trastes (g)
    "PROD-060": 33,  # Micro Fibra Azul
    "PROD-085": 1,  # Jalador para vidrios con esponja
}

app = create_app()

with app.app_context():
    print("[*] CORRIGIENDO STOCK_ACTUAL DE PRODUCTOS...")

    for sku, stock_correcto in stock_real.items():
        prod = Producto.query.filter_by(sku=sku).first()
        if prod:
            stock_anterior = prod.stock_actual
            prod.stock_actual = stock_correcto
            db.session.add(prod)
            print(f"[OK] {sku} ({prod.nombre})")
            print(f"     Stock anterior: {stock_anterior}")
            print(f"     Stock corregido: {stock_correcto}")
        else:
            print(f"[ERROR] PRODUCTO NO ENCONTRADO: {sku}")
            exit(1)

    db.session.commit()

    print("\n[*] VERIFICANDO STOCK CORREGIDO...")
    for sku in stock_real.keys():
        prod = Producto.query.filter_by(sku=sku).first()
        print(f"[OK] {sku}: stock_actual={prod.stock_actual}")

    print("\n[SUCCESS] STOCK CORREGIDO EXITOSAMENTE!")
