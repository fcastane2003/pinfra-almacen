# Script para revisar el historial de consumos PEPS/FIFO
# Muestra los últimos 20 registros de la tabla historial_consumo_lotes


import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.models import db
from src.models.reportes import HistorialConsumoLote
from src.models.inventario import Producto


def mostrar_historial_consumos(limit=20):
    print(f"Últimos {limit} consumos registrados en historial_consumo_lotes:")
    consumos = (
        HistorialConsumoLote.query.order_by(HistorialConsumoLote.fecha_consumo.desc())
        .limit(limit)
        .all()
    )
    for c in consumos:
        producto = Producto.query.get(c.producto_id)
        print(
            f"Fecha: {c.fecha_consumo:%Y-%m-%d %H:%M:%S} | Producto: {producto.nombre if producto else c.producto_id} | Lote: {c.lote_id} | Cantidad: {c.cantidad_consumida} | Costo: {c.costo_unitario_en_consumo} | Req: {c.requisicion_id}"
        )


if __name__ == "__main__":
    from app import app

    with app.app_context():
        mostrar_historial_consumos()
