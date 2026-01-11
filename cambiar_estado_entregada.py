from datetime import datetime
from app import app, db
from src.models.requisiciones import Requisicion
from src.models.inventario import Producto, MovimientoInventario

with app.app_context():
    # Buscar las 7 requisiciones en estado Aprobada
    requisiciones = Requisicion.query.filter_by(estado="Aprobada").limit(7).all()

    print(f"Procesando {len(requisiciones)} requisiciones...\n")

    for req in requisiciones:
        try:
            # Cambiar estado a Entregada
            req.estado = "Entregada"
            req.fecha_entrega = datetime.now()

            # Descontar stock del inventario
            for detalle in req.detalles:
                producto = Producto.query.get(detalle.producto_id)
                if producto:
                    # Registrar movimiento de inventario
                    movimiento = MovimientoInventario(
                        tipo="SALIDA",
                        producto_id=producto.id,
                        cantidad=detalle.cantidad_solicitada,
                        referencia_tipo="requisicion",
                        referencia_id=req.id,
                        usuario_id=3,  # Usuario francisco.castaneda
                    )
                    db.session.add(movimiento)

                    # Descontar stock
                    producto.stock_actual -= detalle.cantidad_solicitada
                    detalle.cantidad_entregada = detalle.cantidad_solicitada

            db.session.commit()
            print(f"OK - {req.numero} -> ENTREGADA")
        except Exception as e:
            db.session.rollback()
            print(f"ERROR - {req.numero}: {str(e)}")

    print("\nProceso completado!")
