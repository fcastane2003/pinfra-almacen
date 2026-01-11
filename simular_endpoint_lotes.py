#!/usr/bin/env python3
"""
SIMULAR RESPUESTA DEL ENDPOINT /trazabilidad/lotes/<id>
para PROD-65
"""

from app import app, db
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.services.trazabilidad_fifo import TrazabilidadFifoService
import json

with app.app_context():
    print("\n" + "=" * 80)
    print("SIMULANDO LLAMADA A ENDPOINT: GET /api/inventario/trazabilidad/lotes/65")
    print("=" * 80)

    # Simular lo que hace el endpoint
    producto_id = 65

    # Obtener lotes disponibles (como hace el servicio)
    lotes = TrazabilidadFifoService.obtener_lotes_disponibles(producto_id)

    print(f"\n[PASO 1] Lotes obtenidos del servicio: {len(lotes)} lotes")
    for i, lote in enumerate(lotes, 1):
        print(
            f"  {i}. {lote.numero_lote:20} | Disponible: {lote.cantidad_disponible:8} | Estado: {lote.estado}"
        )

    # Construir respuesta JSON (como haría el endpoint)
    print("\n[PASO 2] Respuesta JSON que envía el endpoint:")
    respuesta = {
        "lotes_disponibles": [lote.to_dict() for lote in lotes],
        "entradas_recientes": len(lotes),
        "salidas_recientes": len(lotes),
        "total_stock_disponible": float(sum(l.cantidad_disponible for l in lotes)),
    }

    # Mostrar JSON
    print(json.dumps(respuesta, indent=2, default=str))

    print("\n" + "=" * 80)
    print("VERIFICACIÓN: ¿Hay 4 lotes? ¿Incluye OC-909, OC-927, OC-INICIAL-65?")
    print("=" * 80)
