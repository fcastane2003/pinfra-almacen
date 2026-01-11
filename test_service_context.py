#!/usr/bin/env python
"""
Script de diagnóstico para verificar qué retorna el servicio de trazabilidad
"""
import sys

sys.path.insert(0, "/almacen-pinfra")

from app import app
from src.services.trazabilidad_fifo import TrazabilidadFifoService

with app.app_context():
    # Testear producto 3
    print("=== PRODUCTO 3 ===")
    resultado = TrazabilidadFifoService.obtener_trazabilidad_producto(3)
    print(f"Stock Actual: {resultado['stock_actual']}")
    print(f"Total Entrada: {resultado['total_entrada']}")
    print(f"Total Salida: {resultado['total_salida']}")
    print(f"Número de lotes: {len(resultado['lotes'])}")

    lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(3)
    print(f"Lotes disponibles: {len(lotes_disponibles)}")

    # Testear producto 8
    print("\n=== PRODUCTO 8 ===")
    resultado = TrazabilidadFifoService.obtener_trazabilidad_producto(8)
    print(f"Stock Actual: {resultado['stock_actual']}")
    print(f"Total Entrada: {resultado['total_entrada']}")
    print(f"Número de lotes: {len(resultado['lotes'])}")

    lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(8)
    print(f"Lotes disponibles: {len(lotes_disponibles)}")

    # Testear producto 65
    print("\n=== PRODUCTO 65 ===")
    resultado = TrazabilidadFifoService.obtener_trazabilidad_producto(65)
    print(f"Stock Actual: {resultado['stock_actual']}")
    print(f"Total Entrada: {resultado['total_entrada']}")
    print(f"Número de lotes: {len(resultado['lotes'])}")

    lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(65)
    print(f"Lotes disponibles: {len(lotes_disponibles)}")
