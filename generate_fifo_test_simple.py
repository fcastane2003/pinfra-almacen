"""
Script para generar datos FIFO de prueba realistas desde cero
Crea lotes, entradas y distribuciones basadas en productos existentes
"""

from datetime import datetime, timedelta
from decimal import Decimal
import random
import sys
import io

# Fix encoding issues on Windows
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def generate_test_fifo_data():
    """Genera datos FIFO de prueba realistas"""
    from app import app, db
    from src.models.inventario import Producto
    from src.models.trazabilidad_fifo import (
        TrazabilidadLotesFifo,
        DistribucionSalidasLote,
    )
    from src.models.requisiciones import Requisicion
    from src.services.trazabilidad_fifo import TrazabilidadFifoService

    with app.app_context():
        try:
            print("[FIFO] Iniciando generación de datos...")

            # Limpiar previos
            TrazabilidadLotesFifo.query.delete()
            DistribucionSalidasLote.query.delete()
            db.session.commit()
            print("[FIFO] Base limpiada")

            # Obtener productos
            productos = Producto.query.limit(10).all()
            print(f"[FIFO] {len(productos)} productos encontrados")

            lotes_creados = 0
            distribuciones_creadas = 0

            # PASO 1: Crear lotes
            print("\n[FIFO] PASO 1: Creando lotes...")
            ordenes_ids = list(range(1, 6))  # IDs de órdenes de compra
            proveedores_ids = list(range(1, 4))  # IDs de proveedores

            for producto in productos:
                # Crear 2-3 lotes por producto
                num_lotes = random.randint(2, 3)
                for lote_num in range(num_lotes):
                    try:
                        fecha = datetime.now() - timedelta(days=random.randint(0, 60))
                        cantidad = Decimal(random.randint(20, 100))

                        lote = TrazabilidadLotesFifo(
                            producto_id=producto.id,
                            orden_compra_id=random.choice(ordenes_ids),
                            numero_lote=f"LOTE-{producto.sku[:3]}-{fecha.strftime('%Y%m%d')}-{lote_num+1:03d}",
                            cantidad_inicial=cantidad,
                            cantidad_disponible=cantidad,
                            cantidad_distribuida=Decimal(0),
                            fecha_entrada=fecha.date(),
                            proveedor_id=random.choice(proveedores_ids),
                            estado="Disponible",
                        )
                        db.session.add(lote)
                        lotes_creados += 1
                        print(f"  OK {producto.nombre}: {lote.numero_lote}")
                    except Exception as e:
                        print(f"  ERROR: {e}")
                        continue

            db.session.commit()
            print(f"[FIFO] Lotes creados: {lotes_creados}")

            # PASO 2: Distribuir lotes a requisiciones
            print("\n[FIFO] PASO 2: Asignando lotes a requisiciones...")
            requisiciones = (
                Requisicion.query.filter(
                    Requisicion.estado.in_(
                        ["Entregada", "entregada", "Completada", "completada"]
                    )
                )
                .limit(5)
                .all()
            )

            for req in requisiciones:
                for detalle in req.detalles[:3]:  # Primeros 3 detalles
                    lotes = (
                        TrazabilidadLotesFifo.query.filter(
                            TrazabilidadLotesFifo.producto_id == detalle.producto_id,
                            TrazabilidadLotesFifo.estado.in_(["Disponible", "Parcial"]),
                        )
                        .order_by(TrazabilidadLotesFifo.fecha_entrada.asc())
                        .all()
                    )

                    if not lotes:
                        continue

                    for lote in lotes:
                        if lote.cantidad_disponible <= 0:
                            continue

                        cantidad_a_usar = min(Decimal(10), lote.cantidad_disponible)

                        try:
                            dist = DistribucionSalidasLote(
                                lote_id=lote.id,
                                requisicion_id=req.id,
                                cantidad_asignada=cantidad_a_usar,
                                fecha_asignacion=datetime.now(),
                                usuario_asignacion_id=req.usuario_entrega_id,
                            )

                            lote.cantidad_disponible -= cantidad_a_usar
                            lote.cantidad_distribuida += cantidad_a_usar
                            if lote.cantidad_disponible == 0:
                                lote.estado = "Agotado"
                            elif lote.cantidad_disponible < lote.cantidad_inicial:
                                lote.estado = "Parcial"

                            db.session.add(dist)
                            distribuciones_creadas += 1
                            print(
                                f"  ✓ Requisición {req.numero}: {cantidad_a_usar} unidades"
                            )
                        except Exception as e:
                            print(f"  ✗ Error: {e}")

            db.session.commit()
            print(f"[FIFO] Distribuciones creadas: {distribuciones_creadas}")

            # RESUMEN
            total_lotes = TrazabilidadLotesFifo.query.count()
            total_dist = DistribucionSalidasLote.query.count()

            print("\n" + "=" * 60)
            print("[FIFO] GENERACION COMPLETADA")
            print("=" * 60)
            print(f"  Lotes: {total_lotes}")
            print(f"  Distribuciones: {total_dist}")
            print(f"  Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")

            return {
                "success": True,
                "lotes": total_lotes,
                "distribuciones": total_dist,
            }

        except Exception as e:
            print(f"[FIFO] Error: {e}")
            import traceback

            traceback.print_exc()
            return {"success": False, "error": str(e)}


if __name__ == "__main__":
    result = generate_test_fifo_data()
    print(f"\nResultado: {result}")
