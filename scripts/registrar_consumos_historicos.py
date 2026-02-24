import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app


def procesar_todas_entregadas():
    app = create_app()
    with app.app_context():
        from src.models import db
        from src.models.requisiciones import Requisicion
        from src.services.servicio_fifo import ServicioFIFO
        from src.models.reportes import HistorialConsumoLote

        def ya_tiene_consumos(requisicion_id):
            return (
                HistorialConsumoLote.query.filter_by(
                    requisicion_id=requisicion_id
                ).count()
                > 0
            )

        entregadas = Requisicion.query.filter_by(estado="Entregada").all()
        print(f"Procesando {len(entregadas)} requisiciones entregadas...")
        for req in entregadas:
            if ya_tiene_consumos(req.id):
                print(f"[OK] Req {req.id} ya tiene consumos registrados. Saltando.")
                continue
            print(f"Procesando Req {req.id} - {req.numero}...")
            fecha_consumo = (
                req.fecha_entrega
                if req.fecha_entrega
                else req.fecha_aprobacion or req.fecha_solicitud
            )
            resultado = ServicioFIFO.procesar_consumo_fifo(
                req.id, fecha_consumo_custom=fecha_consumo
            )
            if resultado.get("exitoso"):
                print(
                    f"  [✔] Consumos PEPS/FIFO registrados correctamente con fecha {fecha_consumo}."
                )
            else:
                print(
                    f"  [✗] Error: {resultado.get('error') or resultado.get('errores')}"
                )


if __name__ == "__main__":
    procesar_todas_entregadas()
