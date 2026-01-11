from app import app, db
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo, DistribucionSalidasLote
from datetime import datetime, timedelta

app.app_context().push()

# Crear lotes
lotes = [
    TrazabilidadLotesFifo(
        numero_lote="LOT-2025-001",
        producto_id=1,
        proveedor_id=1,
        cantidad_inicial=100,
        fecha_entrada=datetime.now() - timedelta(days=30),
        estado="Disponible",
        ubicacion="PASILLO-A-01",
    ),
    TrazabilidadLotesFifo(
        numero_lote="LOT-2025-002",
        producto_id=2,
        proveedor_id=1,
        cantidad_inicial=150,
        fecha_entrada=datetime.now() - timedelta(days=20),
        estado="Parcial",
        ubicacion="PASILLO-B-02",
    ),
]

for lote in lotes:
    db.session.add(lote)

db.session.commit()
print("✅ Datos generados")
