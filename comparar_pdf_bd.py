#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Extract and compare PDF inventory with database
"""

import PyPDF2
import re
import json
from decimal import Decimal

# Extract PDF data
pdf_path = r"C:\Users\francisco.castaneda\Downloads\Inventario_20260110_205429.pdf"
pdf_inventory = {}

with open(pdf_path, "rb") as f:
    reader = PyPDF2.PdfReader(f)
    text = ""
    for page in reader.pages:
        text += page.extract_text()

# Parse the text to extract SKU and Stock values
lines = text.split("\n")

for i, line in enumerate(lines):
    # Look for PROD-XXX pattern
    match = re.search(r"(PROD-\d+)", line)
    if match:
        sku = match.group(1)
        # Get the next line which contains product name and stock
        if i + 1 < len(lines):
            next_line = lines[i + 1]
            # Try to extract stock (first number after product name)
            numbers = re.findall(r"\d+", line + " " + next_line)
            if numbers:
                try:
                    stock = int(numbers[0])  # First number should be stock
                    pdf_inventory[sku] = stock
                    print(f"{sku}: {stock}")
                except:
                    pass

# Now compare with database
from app import create_app
from src.models.inventario import Producto

app = create_app()
with app.app_context():
    print("\n" + "=" * 80)
    print("COMPARACION PDF vs BASE DE DATOS")
    print("=" * 80)

    products = Producto.query.all()

    comparison = {
        "productos_correctos": [],
        "productos_incompletos": [],
        "productos_exceso": [],
        "resumen": {
            "total_pdf": len(pdf_inventory),
            "total_bd": len(products),
            "correctos": 0,
            "incompletos": 0,
            "exceso": 0,
        },
    }

    for prod in products:
        sku = prod.sku
        db_stock = float(prod.stock_actual or 0)
        pdf_stock = pdf_inventory.get(sku, 0)

        if db_stock == pdf_stock:
            comparison["productos_correctos"].append({"sku": sku, "stock": db_stock})
            comparison["resumen"]["correctos"] += 1
            print(f"OK: {sku} = {db_stock}")
        elif db_stock < pdf_stock:
            diff = pdf_stock - db_stock
            comparison["productos_incompletos"].append(
                {"sku": sku, "bd": db_stock, "pdf": pdf_stock, "falta": diff}
            )
            comparison["resumen"]["incompletos"] += 1
            print(f"FALTA: {sku} BD={db_stock} PDF={pdf_stock} (falta {diff})")
        else:
            diff = db_stock - pdf_stock
            comparison["productos_exceso"].append(
                {"sku": sku, "bd": db_stock, "pdf": pdf_stock, "exceso": diff}
            )
            comparison["resumen"]["exceso"] += 1
            print(f"EXCESO: {sku} BD={db_stock} PDF={pdf_stock} (exceso {diff})")

    # Save comparison
    with open("comparacion_pdf_bd.json", "w") as f:
        json.dump(comparison, f, indent=2)

    print("\n[OK] Comparacion guardada en comparacion_pdf_bd.json")
