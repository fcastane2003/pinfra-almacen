#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Extract inventory data from PDF
"""

import PyPDF2
import re

pdf_path = r"C:\Users\francisco.castaneda\Downloads\Inventario_20260110_205429.pdf"

try:
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        print(f"Total pages: {len(reader.pages)}")

        text = ""
        for page_num, page in enumerate(reader.pages):
            print(f"\n=== PAGE {page_num + 1} ===")
            page_text = page.extract_text()
            print(page_text[:500])  # Print first 500 chars
            text += page_text

except ImportError:
    print("PyPDF2 not installed. Trying pdfplumber...")
    try:
        import pdfplumber

        with pdfplumber.open(pdf_path) as pdf:
            print(f"Total pages: {len(pdf.pages)}")
            for page_num, page in enumerate(pdf.pages):
                print(f"\n=== PAGE {page_num + 1} ===")
                text = page.extract_text()
                print(text[:500] if text else "No text found")

                # Try to extract tables
                tables = page.extract_tables()
                if tables:
                    print(f"\nFound {len(tables)} table(s)")
                    for t_idx, table in enumerate(tables):
                        print(f"\nTable {t_idx + 1}:")
                        for row in table[:5]:  # First 5 rows
                            print(row)
    except ImportError:
        print("pdfplumber not installed either.")
        print("Will try to read as text...")
