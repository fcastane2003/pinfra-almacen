#!/usr/bin/env python
"""
Generar datos de prueba para trazabilidad FIFO
"""
from app import app, db
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo, DistribucionSalidasLote
from datetime import datetime, timedelta

with app.app_context():
    print("🔄 Generando datos de prueba para FIFO...")

    # Datos de prueba
    lotes_data = [
        {
            "numero_lote": "LOT-2025-001",
            "producto_id": 1,
            "proveedor_id": 1,
            "cantidad_inicial": 100,
            "fecha_entrada": datetime.now() - timedelta(days=30),
            "estado": "Disponible",
            "ubicacion": "PASILLO-A-01",
        },
        {
            "numero_lote": "LOT-2025-002",
            "producto_id": 2,
            "proveedor_id": 1,
            "cantidad_inicial": 150,
            "fecha_entrada": datetime.now() - timedelta(days=20),
            "estado": "Parcial",
            "ubicacion": "PASILLO-B-02",
        },
        {
            "numero_lote": "LOT-2025-003",
            "producto_id": 3,
            "proveedor_id": 2,
            "cantidad_inicial": 200,
            "fecha_entrada": datetime.now() - timedelta(days=10),
            "estado": "Disponible",
            "ubicacion": "PASILLO-C-03",
        },
        {
            "numero_lote": "LOT-2025-004",
            "producto_id": 1,
            "proveedor_id": 2,
            "cantidad_inicial": 80,
            "fecha_entrada": datetime.now() - timedelta(days=5),
            "estado": "Agotado",
            "ubicacion": "PASILLO-A-04",
        },
        {
            "numero_lote": "LOT-2026-001",
            "producto_id": 4,
            "proveedor_id": 3,
            "cantidad_inicial": 300,
            "fecha_entrada": datetime.now() - timedelta(days=2),
            "estado": "Disponible",
            "ubicacion": "PASILLO-D-01",
        },
    ]

    # Crear lotes
    for lote_data in lotes_data:
        lote = TrazabilidadLotesFifo(**lote_data)
        db.session.add(lote)

    db.session.commit()
    print(f"✓ Creados {len(lotes_data)} lotes de prueba")

    # Crear algunas distribuciones (salidas)
    salidas_data = [
        {
            "lote_id": 1,
            "requisicion_id": 1,
            "cantidad_asignada": 25,
            "fecha_asignacion": datetime.now() - timedelta(days=25),
            "usuario_id": 1,
        },
        {
            "lote_id": 2,
            "requisicion_id": 2,
            "cantidad_asignada": 50,
            "fecha_asignacion": datetime.now() - timedelta(days=15),
            "usuario_id": 2,
        },
        {
            "lote_id": 1,
            "requisicion_id": 3,
            "cantidad_asignada": 75,
            "fecha_asignacion": datetime.now() - timedelta(days=10),
            "usuario_id": 1,
        },
        {
            "lote_id": 4,
            "requisicion_id": 4,
            "cantidad_asignada": 80,
            "fecha_asignacion": datetime.now() - timedelta(days=3),
            "usuario_id": 2,
        },
    ]

    for salida_data in salidas_data:
        salida = DistribucionSalidasLote(**salida_data)
        db.session.add(salida)

    db.session.commit()
    print(f"✓ Creadas {len(salidas_data)} distribuciones de prueba")

    # Verificar
    count_lotes = db.session.query(TrazabilidadLotesFifo).count()
    count_salidas = db.session.query(DistribucionSalidasLote).count()

    print(f"\n📊 Estado actual:")
    print(f"   Lotes FIFO: {count_lotes}")
    print(f"   Distribuciones: {count_salidas}")
    print("✅ Datos de prueba generados exitosamente")
