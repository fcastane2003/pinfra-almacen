#!/usr/bin/env python
"""
Script de diagnóstico para verificar qué retorna el endpoint de trazabilidad
sin necesidad de autenticación (para testing)
"""

from src.services.trazabilidad_fifo import TrazabilidadFifoService
import json

# Testear producto 3
print("=== PRODUCTO 3 (BD: 2 lotes, 40 unidades) ===")
resultado = TrazabilidadFifoService.obtener_trazabilidad_producto(3)
print(f"Stock Actual: {resultado['stock_actual']}")
print(f"Total Entrada: {resultado['total_entrada']}")
print(f"Total Salida: {resultado['total_salida']}")
print(f"Número de lotes: {len(resultado['lotes'])}")
print(
    f"Lotes: {json.dumps([{l['numero_lote']: l['cantidad_inicial']} for l in resultado['lotes']], indent=2, default=str)}"
)

lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(3)
print(f"\nLotes disponibles: {len(lotes_disponibles)}")
for lote in lotes_disponibles:
    print(f"  - {lote.numero_lote}: {lote.cantidad_disponible} unidades")

# Testear producto 8
print("\n=== PRODUCTO 8 (BD: 3 lotes, 2000 unidades) ===")
resultado = TrazabilidadFifoService.obtener_trazabilidad_producto(8)
print(f"Stock Actual: {resultado['stock_actual']}")
print(f"Total Entrada: {resultado['total_entrada']}")
print(f"Total Salida: {resultado['total_salida']}")
print(f"Número de lotes: {len(resultado['lotes'])}")

lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(8)
print(f"\nLotes disponibles: {len(lotes_disponibles)}")
for lote in lotes_disponibles:
    print(f"  - {lote.numero_lote}: {lote.cantidad_disponible} unidades")

# Testear producto 65
print("\n=== PRODUCTO 65 (BD: 3 lotes, 756 unidades) ===")
resultado = TrazabilidadFifoService.obtener_trazabilidad_producto(65)
print(f"Stock Actual: {resultado['stock_actual']}")
print(f"Total Entrada: {resultado['total_entrada']}")
print(f"Total Salida: {resultado['total_salida']}")
print(f"Número de lotes: {len(resultado['lotes'])}")

lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(65)
print(f"\nLotes disponibles: {len(lotes_disponibles)}")
for lote in lotes_disponibles:
    print(f"  - {lote.numero_lote}: {lote.cantidad_disponible} unidades")
