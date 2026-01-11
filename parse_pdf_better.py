#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Better PDF parsing - extract inventory data using pdfplumber
"""

try:
    import pdfplumber

    pdf_path = r"C:\Users\francisco.castaneda\Downloads\Inventario_20260110_205429.pdf"
    pdf_inventory = {}

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            print(f"\n=== PAGE {page_num + 1} ===")

            # Try to extract tables
            tables = page.extract_tables()

            if tables:
                for table_idx, table in enumerate(tables):
                    print(f"\nTable {table_idx + 1}:")

                    # Skip header rows and process data
                    for row_idx, row in enumerate(table):
                        if row_idx < 2:  # Skip header
                            print(f"  HEADER: {row}")
                            continue

                        # Row structure: [SKU, Product Name, Stock, Cost, Total, Status]
                        if row[0] and "PROD" in str(row[0]):
                            sku = str(row[0]).strip()
                            # Stock is in column 2 (index 2)
                            stock_val = row[2] if len(row) > 2 else 0

                            try:
                                # Clean and convert to number
                                stock = float(
                                    str(stock_val)
                                    .replace("$", "")
                                    .replace(",", "")
                                    .strip()
                                )
                                pdf_inventory[sku] = int(stock)
                                print(f"  {sku}: {int(stock)}")
                            except:
                                print(f"  {sku}: ERROR parsing stock from {stock_val}")

    print(f"\n\nTotal extracted: {len(pdf_inventory)}")

    # Save to file for inspection
    with open("pdf_inventory_extracted.txt", "w") as f:
        for sku in sorted(pdf_inventory.keys()):
            f.write(f"{sku}: {pdf_inventory[sku]}\n")

    print("Saved to pdf_inventory_extracted.txt")

except ImportError:
    print("pdfplumber not available, trying PyPDF2...")
