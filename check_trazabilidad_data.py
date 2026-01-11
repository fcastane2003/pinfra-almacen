#!/usr/bin/env python3
import os
import sys

os.chdir(r"c:\Users\francisco.castaneda\almacen-pinfra")
sys.path.insert(0, r"c:\Users\francisco.castaneda\almacen-pinfra")

from app import app
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.models.productos import Producto
from src.services.trazabilidad_fifo import TrazabilidadFifoService

with app.app_context():
    producto = Producto.query.get(65)
    print(f"\n=== PRODUCTO ===")
    print(f"ID: {producto.id}, Nombre: {producto.nombre}")
    print(f"Stock: {producto.stock_actual}")

    trazabilidad = TrazabilidadFifoService.obtener_trazabilidad_producto(65)
    print(f"\n=== SERVICIO ===")
    print(f"Total entrada: {trazabilidad['total_entrada']}")
    print(f"Total salida: {trazabilidad['total_salida']}")
    print(f"Stock servicio: {trazabilidad['stock_actual']}")

    lotes_disponibles = TrazabilidadFifoService.obtener_lotes_disponibles(65)
    print(f"\n=== LOTES (primeros 5 de {len(lotes_disponibles)}) ===")
    for i, lote in enumerate(lotes_disponibles[:5]):
        d = lote.to_dict()
        print(
            f"{i+1}. OC={d['orden_numero']}, Qty={d['cantidad_inicial']}, Dispon={d['cantidad_disponible']}, Prove={d['proveedor_nombre']}"
        )
