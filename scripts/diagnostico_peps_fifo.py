"""
Diagnóstico de datos para reporte PEPS/FIFO
Lista productos y lotes con datos faltantes o inconsistentes
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import db
from src.models.inventario import Producto, Lote

print("\n=== Diagnóstico de Productos ===")
productos = Producto.query.all()
for p in productos:
    errores = []
    if not p.sku or p.sku.strip() == "":
        errores.append("SKU vacío")
    if not p.nombre or p.nombre.strip() == "":
        errores.append("Nombre vacío")
    if errores:
        print(f"ID: {p.id} | Errores: {', '.join(errores)}")

print("\n=== Diagnóstico de Lotes ===")
lotes = Lote.query.all()
for l in lotes:
    errores = []
    if l.cantidad_disponible is None or float(l.cantidad_disponible) <= 0:
        errores.append("Stock <= 0")
    if l.costo_unitario is None or float(l.costo_unitario) <= 0:
        errores.append("Costo unitario <= 0")
    if not l.codigo_lote or l.codigo_lote.strip() == "":
        errores.append("Código de lote vacío")
    if not l.producto or not l.producto.sku:
        errores.append("Producto sin SKU")
    if errores:
        print(
            f"Lote ID: {l.id} | Producto: {l.producto.nombre if l.producto else 'N/A'} | Errores: {', '.join(errores)}"
        )

print("\n=== Diagnóstico completado ===")
