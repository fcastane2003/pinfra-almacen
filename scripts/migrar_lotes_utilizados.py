"""
Script de migración: lotes_utilizados (JSON) a tabla relacional requisiciones_detalle_lotes

Este script recorre todos los registros de requisiciones_detalle con lotes_utilizados no nulo,
parsea el JSON y crea los registros correspondientes en requisiciones_detalle_lotes.

Debe ejecutarse una sola vez antes de eliminar el campo lotes_utilizados.
"""

import os
import sys
import json
from datetime import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import db
from src.models.requisiciones import RequisicionDetalle, RequisicionDetalleLote


def migrar_lotes_utilizados():
    detalles = RequisicionDetalle.query.filter(
        RequisicionDetalle.lotes_utilizados != None
    ).all()
    total = 0
    for detalle in detalles:
        try:
            lotes_data = json.loads(detalle.lotes_utilizados)
        except Exception as e:
            print(f"Error parseando detalle_id={detalle.id}: {e}")
            continue
        for idx, lote in enumerate(lotes_data, 1):
            try:
                nuevo = RequisicionDetalleLote(
                    requisicion_id=detalle.requisicion_id,
                    requisicion_detalle_id=detalle.id,
                    producto_id=detalle.producto_id,
                    lote_id=lote.get("lote_id"),
                    cantidad_consumida=lote.get("cantidad", 0),
                    costo_unitario=lote.get("costo_unitario", 0),
                    costo_total=float(lote.get("cantidad", 0))
                    * float(lote.get("costo_unitario", 0)),
                    orden_consumo=idx,
                    fecha_consumo=(
                        datetime.fromisoformat(lote["asignado_en"])
                        if "asignado_en" in lote
                        else datetime.utcnow()
                    ),
                )
                db.session.add(nuevo)
                total += 1
            except Exception as e:
                print(f"Error migrando lote en detalle_id={detalle.id}: {e}")
    db.session.commit()
    print(f"Migración completada. Registros creados: {total}")


if __name__ == "__main__":
    from app import app

    with app.app_context():
        migrar_lotes_utilizados()
