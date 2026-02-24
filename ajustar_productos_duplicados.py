#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para ajustar productos duplicados en órdenes de compra y requisiciones

Transferencias:
- PROD-075 → PROD-008
- PROD-076 → PROD-072
- PROD-077 → PROD-047
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from src.models.compras import OrdenCompraDetalle
from src.models.requisiciones import RequisicionDetalle
from src.models.inventario import Producto

app = create_app()


def realizar_ajuste():
    """Realiza el ajuste de productos duplicados"""

    with app.app_context():
        print("\n" + "=" * 80)
        print("AJUSTE DE PRODUCTOS DUPLICADOS EN ÓRDENES Y REQUISICIONES")
        print("=" * 80)

        # Mapeo de transferencias
        transferencias = {
            "PROD-075": "PROD-008",
            "PROD-076": "PROD-072",
            "PROD-077": "PROD-047",
        }

        total_oc_movidas = 0
        total_req_movidas = 0

        try:
            for sku_origen, sku_destino in transferencias.items():
                print(f"\n{'─' * 80}")
                print(f"Transferencia: {sku_origen} → {sku_destino}")
                print(f"{'─' * 80}")

                # Obtener productos
                prod_origen = Producto.query.filter_by(sku=sku_origen).first()
                prod_destino = Producto.query.filter_by(sku=sku_destino).first()

                if not prod_origen:
                    print(f"❌ ERROR: Producto {sku_origen} no encontrado")
                    continue

                if not prod_destino:
                    print(f"❌ ERROR: Producto {sku_destino} no encontrado")
                    continue

                # ========================================================================
                # 1. TRANSFERIR ÓRDENES DE COMPRA
                # ========================================================================
                print(f"\n[1] ÓRDENES DE COMPRA")
                print("─" * 40)

                oc_detalles = OrdenCompraDetalle.query.filter_by(
                    producto_id=prod_origen.id
                ).all()

                if oc_detalles:
                    print(f"Detalles de OC a transferir: {len(oc_detalles)}")

                    cantidad_total_oc = 0
                    for detalle in oc_detalles:
                        # Verificar si ya existe para esta OC
                        existe = OrdenCompraDetalle.query.filter_by(
                            orden_compra_id=detalle.orden_compra_id,
                            producto_id=prod_destino.id,
                        ).first()

                        if existe:
                            # Sumar cantidades
                            print(
                                f"  ⚠️  OC #{detalle.orden_compra_id}: Ya existe detalle para {sku_destino}"
                            )
                            print(
                                f"      Sumando: {float(detalle.cantidad)} + {float(existe.cantidad)}"
                            )
                            existe.cantidad = float(existe.cantidad) + float(
                                detalle.cantidad
                            )
                            db.session.delete(detalle)
                        else:
                            # Cambiar producto
                            print(
                                f"  ✓ OC #{detalle.orden_compra_id}: {float(detalle.cantidad)} unidades"
                            )
                            detalle.producto_id = prod_destino.id

                        cantidad_total_oc += float(detalle.cantidad)

                    print(f"Total OC transferidas: {cantidad_total_oc:.2f} unidades")
                    total_oc_movidas += len(oc_detalles)
                else:
                    print("No hay órdenes de compra para transferir")

                # ========================================================================
                # 2. TRANSFERIR REQUISICIONES
                # ========================================================================
                print(f"\n[2] REQUISICIONES")
                print("─" * 40)

                req_detalles = RequisicionDetalle.query.filter_by(
                    producto_id=prod_origen.id
                ).all()

                if req_detalles:
                    print(
                        f"Detalles de requisiciones a transferir: {len(req_detalles)}"
                    )

                    cantidad_total_req = 0
                    for detalle in req_detalles:
                        # Verificar si ya existe para esta requisición
                        existe = RequisicionDetalle.query.filter_by(
                            requisicion_id=detalle.requisicion_id,
                            producto_id=prod_destino.id,
                        ).first()

                        if existe:
                            # Sumar cantidades
                            print(
                                f"  ⚠️  REQ #{detalle.requisicion_id}: Ya existe detalle para {sku_destino}"
                            )
                            print(
                                f"      Solicitado: {float(detalle.cantidad_solicitada)} + {float(existe.cantidad_solicitada)}"
                            )
                            existe.cantidad_solicitada = float(
                                existe.cantidad_solicitada
                            ) + float(detalle.cantidad_solicitada)
                            if detalle.cantidad_entregada:
                                existe.cantidad_entregada = float(
                                    existe.cantidad_entregada or 0
                                ) + float(detalle.cantidad_entregada or 0)
                            db.session.delete(detalle)
                        else:
                            # Cambiar producto
                            print(
                                f"  ✓ REQ #{detalle.requisicion_id}: {float(detalle.cantidad_solicitada)} solicitadas"
                            )
                            detalle.producto_id = prod_destino.id

                        cantidad_total_req += float(detalle.cantidad_solicitada or 0)

                    print(
                        f"Total requisiciones transferidas: {cantidad_total_req:.2f} unidades"
                    )
                    total_req_movidas += len(req_detalles)
                else:
                    print("No hay requisiciones para transferir")

            # ========================================================================
            # 3. GUARDAR CAMBIOS
            # ========================================================================
            print(f"\n{'=' * 80}")
            print("GUARDANDO CAMBIOS EN BASE DE DATOS")
            print(f"{'=' * 80}")

            db.session.commit()
            print("\n✅ Cambios guardados exitosamente\n")
            print(f"Total detalles de OC movidos: {total_oc_movidas}")
            print(f"Total detalles de requisiciones movidos: {total_req_movidas}")

            # Mostrar resumen final
            print(f"\n{'=' * 80}")
            print("RESUMEN FINAL DEL INVENTARIO")
            print(f"{'=' * 80}\n")

            skus = [
                "PROD-075",
                "PROD-076",
                "PROD-077",
                "PROD-008",
                "PROD-072",
                "PROD-047",
            ]

            for sku in skus:
                prod = Producto.query.filter_by(sku=sku).first()
                if prod:
                    oc_count = OrdenCompraDetalle.query.filter_by(
                        producto_id=prod.id
                    ).count()
                    req_count = RequisicionDetalle.query.filter_by(
                        producto_id=prod.id
                    ).count()

                    print(f"{sku} - {prod.nombre}")
                    print(f"  Stock Actual: {float(prod.stock_actual):.2f}")
                    print(f"  Detalles OC: {oc_count}")
                    print(f"  Detalles Requisiciones: {req_count}")
                    print()

        except Exception as e:
            print(f"\n❌ Error durante el procesamiento: {e}")
            db.session.rollback()
            import traceback

            traceback.print_exc()
            raise


if __name__ == "__main__":
    try:
        realizar_ajuste()
        print("\n✅ Script ejecutado exitosamente")
    except Exception as e:
        print(f"\n❌ Fallo crítico: {e}")
        sys.exit(1)
