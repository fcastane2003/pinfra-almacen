#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Final: Update database to match PDF inventory exactly
"""

import pdfplumber
from app import create_app
from src.models.inventario import Producto
from decimal import Decimal

# Extract PDF inventory
pdf_path = r"C:\Users\francisco.castaneda\Downloads\Inventario_20260110_205429.pdf"
pdf_inventory = {}

with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages:
        tables = page.extract_tables()
        if tables:
            for table in tables:
                for row_idx, row in enumerate(table):
                    if row_idx < 2:  # Skip headers
                        continue

                    if row[0] and "PROD" in str(row[0]):
                        sku = str(row[0]).strip()
                        try:
                            stock = int(
                                float(
                                    str(row[2])
                                    .replace("$", "")
                                    .replace(",", "")
                                    .strip()
                                )
                            )
                            pdf_inventory[sku] = stock
                        except:
                            pass

print(f"Extracted {len(pdf_inventory)} products from PDF\n")

# Update database
app = create_app()
with app.app_context():
    from src.models import db

    updated_count = 0
    changes = []

    for prod in Producto.query.all():
        sku = prod.sku
        pdf_stock = pdf_inventory.get(sku)

        if pdf_stock is not None:
            current_stock = float(prod.stock_actual or 0)

            if current_stock != pdf_stock:
                prod.stock_actual = Decimal(str(pdf_stock))
                updated_count += 1
                changes.append(
                    {"sku": sku, "antes": current_stock, "despues": pdf_stock}
                )
                print(f"UPDATE: {sku} {current_stock} -> {pdf_stock}")

    if updated_count > 0:
        try:
            db.session.commit()
            print(f"\n[OK] {updated_count} productos actualizados exitosamente")

            # Print summary
            total_changed = sum(abs(c["antes"] - c["despues"]) for c in changes)
            print(f"Total de unidades ajustadas: {total_changed}")

        except Exception as e:
            print(f"\n[ERROR] {e}")
            db.session.rollback()
    else:
        print("\n[INFO] Ningun cambio fue necesario - BD ya coincide con PDF")
