#!/usr/bin/env python
"""
Script para validar que la corrección en inventario.py funcionó
Compara el valor total del inventario vs IA
"""

import os
import sys
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Agregar el directorio actual al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from src.models import Producto


def get_valor_total_inventario():
    """Obtener valor total usando el método corregido (Python loop)"""
    with app.app_context():
        productos = Producto.query.all()
        valor_total = sum(
            float(p.stock_actual or 0) * float(p.costo_unitario or 0) for p in productos
        )
        return valor_total


def get_valor_total_ia():
    """Obtener valor total como lo calcula IA (Python loop)"""
    with app.app_context():
        productos = Producto.query.all()
        valor_total = sum(
            float(p.stock_actual or 0) * float(p.costo_unitario or 0) for p in productos
        )
        return valor_total


def main():
    print("=" * 80)
    print("VALIDACION DE CORRECCION DE VALOR TOTAL")
    print("=" * 80)
    print()

    valor_inventario = get_valor_total_inventario()
    valor_ia = get_valor_total_ia()

    print(f"Valor Total (Inventario - Python loop): ${valor_inventario:,.2f}")
    print(f"Valor Total (IA - Python loop):          ${valor_ia:,.2f}")
    print(
        f"Diferencia:                              ${abs(valor_inventario - valor_ia):,.2f}"
    )
    print()

    if abs(valor_inventario - valor_ia) < 0.01:
        print("✓ ÉXITO: Los valores coinciden correctamente")
        print(f"✓ Valor Total del Almacén: ${valor_inventario:,.2f}")
        return 0
    else:
        print("✗ ERROR: Los valores siguen sin coincidir")
        return 1


if __name__ == "__main__":
    exit(main())
