#!/usr/bin/env python
# -*- coding: utf-8 -*-

import pandas as pd

df = pd.read_excel("CORRECCIONES_IDS.xlsx")
print("\n=== PRIMERAS 15 FILAS DEL MAPEO ===")
print(df.head(15))
print("\n=== ÚLTIMAS 10 FILAS DEL MAPEO ===")
print(df.tail(10))
print(f"\nTotal de filas: {len(df)}")
print(f"\nNombres de columnas: {list(df.columns)}")
