from app import app, db
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from datetime import datetime, timedelta

app.app_context().push()

# Crear lotes
lotes = [
    TrazabilidadLotesFifo(
        numero_lote="LOT-2025-001",
        producto_id=1,
        orden_compra_id=1,
        cantidad_inicial=100,
        cantidad_disponible=75,
        fecha_entrada=datetime.now().date() - timedelta(days=30),
        estado="Disponible",
        proveedor_id=1,
    ),
    TrazabilidadLotesFifo(
        numero_lote="LOT-2025-002",
        producto_id=2,
        orden_compra_id=2,
        cantidad_inicial=150,
        cantidad_disponible=150,
        fecha_entrada=datetime.now().date() - timedelta(days=20),
        estado="Disponible",
        proveedor_id=1,
    ),
    TrazabilidadLotesFifo(
        numero_lote="LOT-2025-003",
        producto_id=3,
        orden_compra_id=3,
        cantidad_inicial=200,
        cantidad_disponible=100,
        fecha_entrada=datetime.now().date() - timedelta(days=10),
        estado="Parcial",
        proveedor_id=2,
    ),
]

for lote in lotes:
    db.session.add(lote)

db.session.commit()
print("✅ Datos FIFO generados")
