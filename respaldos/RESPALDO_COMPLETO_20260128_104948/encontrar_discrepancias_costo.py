#!/usr/bin/env python3
"""
ENCONTRAR EXACTAMENTE DONDE ESTAN LOS $25.65 FALTANTES
Comparando costo_unitario en la BD vs lo que ORM traduce
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.inventario import Producto
from flask import Flask
from config import config
from decimal import Decimal
from sqlalchemy import text


def encontrar_discrepancias_costo():
    """Encuentra exactamente dónde están las discrepancias de costo"""

    app = Flask(__name__)
    app.config.from_object(config["development"])
    db.init_app(app)

    with app.app_context():
        print("\n" + "=" * 80)
        print("BUSQUEDA DE DISCREPANCIAS EN COSTO_UNITARIO")
        print("=" * 80 + "\n")

        # Obtener datos de SQL sin conversión
        result = db.session.execute(
            text(
                """
            SELECT 
                id,
                nombre,
                stock_actual,
                costo_unitario,
                CAST(stock_actual * costo_unitario AS FLOAT) as valor_sql_float,
                CAST(costo_unitario AS TEXT) as costo_text
            FROM productos
            ORDER BY id
        """
            )
        )

        discrepancias = []
        suma_python_manual = 0
        suma_sql_calculado = 0

        print("Comparando ORM vs SQL para cada producto:\n")
        print(
            f"{'ID':>3} | {'Nombre':<30} | {'Costo ORM':>12} | {'Costo SQL':>14} | {'Dif Valor':>10}"
        )
        print("-" * 90)

        for row in result:
            p_id = row[0]
            p_nombre = row[1]
            p_stock = float(row[2])

            # Obtener producto por ORM
            p_orm = Producto.query.get(p_id)

            costo_orm = float(p_orm.costo_unitario or 0)
            costo_sql = float(row[3]) if row[3] is not None else 0.0
            costo_sql_text = row[5]

            valor_orm = p_stock * costo_orm
            valor_sql = float(row[4]) if row[4] is not None else 0.0

            suma_python_manual += valor_orm
            suma_sql_calculado += valor_sql

            diferencia_valor = valor_sql - valor_orm

            if abs(diferencia_valor) > 0.01:
                discrepancias.append(
                    {
                        "id": p_id,
                        "nombre": p_nombre,
                        "stock": p_stock,
                        "costo_orm": costo_orm,
                        "costo_sql": costo_sql,
                        "costo_sql_text": costo_sql_text,
                        "valor_orm": valor_orm,
                        "valor_sql": valor_sql,
                        "diferencia": diferencia_valor,
                    }
                )

                print(
                    f"{p_id:3} | {p_nombre[:30]:<30} | ${costo_orm:>11.4f} | {costo_sql_text:>14} | ${diferencia_valor:>9.2f}"
                )

        print(f"\nTotal de productos con discrepancia: {len(discrepancias)}\n")

        if discrepancias:
            print("\nRESUMEN DE DISCREPANCIAS:")
            print("-" * 80)

            suma_diferencias = sum(d["diferencia"] for d in discrepancias)

            for d in discrepancias:
                print(f"\nID {d['id']}: {d['nombre']}")
                print(f"  Stock: {d['stock']}")
                print(f"  Costo ORM: {d['costo_orm']}")
                print(f"  Costo SQL: {d['costo_sql']} (texto: {d['costo_sql_text']})")
                print(f"  Valor ORM: ${d['valor_orm']:.2f}")
                print(f"  Valor SQL: ${d['valor_sql']:.2f}")
                print(f"  Diferencia: ${d['diferencia']:.2f}")

            print(f"\nSuma de diferencias: ${suma_diferencias:.2f}")
            print(f"Diferencia esperada: $25.65")
            print(f"¿Coincide? {abs(suma_diferencias - 25.65) < 0.01}")


if __name__ == "__main__":
    encontrar_discrepancias_costo()
