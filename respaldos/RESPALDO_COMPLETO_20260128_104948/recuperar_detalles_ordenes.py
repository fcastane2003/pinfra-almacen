#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para recuperar y migrar datos de facturas_detalle a ordenes_compra_detalle

El sistema tiene:
- 12 OrdenCompra registradas
- 0 OrdenCompraDetalle (VACIO)
- 12 Factura registradas
- 206 FacturaDetalle con datos reales

Solucion: Migrar datos de FacturaDetalle a OrdenCompraDetalle usando orden_compra_id
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import db, create_app
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle
from src.models.inventario import Producto

app = create_app()


def diagnosticar_datos():
    """Diagnostica el estado de los datos"""
    with app.app_context():
        print("=" * 70)
        print("DIAGNOSTICO DE DATOS")
        print("=" * 70)

        # Ordenes de Compra
        oc_count = db.session.query(OrdenCompra).count()
        print(f"\n[OK] Total Ordenes de Compra: {oc_count}")

        ocdet_count = db.session.query(OrdenCompraDetalle).count()
        print(
            f"[ERROR] Total Detalles de Ordenes: {ocdet_count} (VACIO - NECESITA RECUPERAR)"
        )

        # Facturas
        fac_count = db.session.query(Factura).count()
        print(f"\n[OK] Total Facturas: {fac_count}")

        facdet_count = db.session.query(FacturaDetalle).count()
        print(f"[OK] Total Detalles de Facturas: {facdet_count} (TIENE DATOS)")

        # Verificar relacion entre Factura y OrdenCompra
        print("\n" + "=" * 70)
        print("RELACION FACTURA <-> ORDEN DE COMPRA")
        print("=" * 70)

        facturas = db.session.query(Factura).all()
        oc_con_factura = 0
        oc_sin_factura = 0

        for factura in facturas:
            if factura.orden_compra_id:
                oc_con_factura += 1
                print(f"\nFactura {factura.numero_factura}")
                print(
                    f"  --> Orden de Compra: {factura.orden_compra.numero if factura.orden_compra else 'N/A'}"
                )
                print(f"  --> Detalles en factura: {len(factura.detalles)}")
                print(f"  --> Total factura: ${factura.total}")

                # Mostrar primeros 3 detalles de esta factura
                for i, detalle in enumerate(factura.detalles[:3]):
                    print(
                        f"    - {detalle.producto.nombre if detalle.producto else 'Producto'}: {detalle.cantidad} x ${detalle.precio_unitario}"
                    )
                if len(factura.detalles) > 3:
                    print(f"    ... y {len(factura.detalles) - 3} detalles mas")
            else:
                oc_sin_factura += 1
                print(
                    f"\nFactura {factura.numero_factura} - NO TIENE ORDEN DE COMPRA ASIGNADA"
                )

        print(f"\n\n  Facturas CON orden de compra: {oc_con_factura}")
        print(f"  Facturas SIN orden de compra: {oc_sin_factura}")

        return oc_con_factura, facdet_count


def recuperar_detalles_ordenes():
    """
    Recupera los detalles de ordenes a partir de las facturas
    """
    with app.app_context():
        print("\n" + "=" * 70)
        print("RECUPERANDO DETALLES DE ORDENES DE COMPRA")
        print("=" * 70)

        try:
            # Obtener todas las facturas que tienen orden de compra
            facturas = (
                db.session.query(Factura)
                .filter(Factura.orden_compra_id.isnot(None))
                .all()
            )

            detalles_migrados = 0
            detalles_existentes = 0

            for factura in facturas:
                orden_compra_id = factura.orden_compra_id

                # Para cada detalle de factura
                for factura_detalle in factura.detalles:
                    # Verificar si ya existe en ordenes_compra_detalle
                    detalle_existente = (
                        db.session.query(OrdenCompraDetalle)
                        .filter(
                            OrdenCompraDetalle.orden_compra_id == orden_compra_id,
                            OrdenCompraDetalle.producto_id
                            == factura_detalle.producto_id,
                        )
                        .first()
                    )

                    if detalle_existente:
                        # Ya existe, solo contar
                        detalles_existentes += 1
                        print(
                            f"  --> Ya existe: OC {factura.orden_compra.numero} - Producto {factura_detalle.producto.sku}"
                        )
                    else:
                        # Crear nuevo detalle
                        nuevo_detalle = OrdenCompraDetalle(
                            orden_compra_id=orden_compra_id,
                            producto_id=factura_detalle.producto_id,
                            cantidad=factura_detalle.cantidad,
                            costo_unitario=factura_detalle.precio_unitario,
                        )
                        db.session.add(nuevo_detalle)
                        detalles_migrados += 1
                        print(
                            f"  [+] Migrado: OC {factura.orden_compra.numero} - "
                            f"Producto {factura_detalle.producto.sku} - "
                            f"Cantidad: {factura_detalle.cantidad}"
                        )

            # Commit de todos los cambios
            db.session.commit()

            # Verificar resultados
            nuevo_count = db.session.query(OrdenCompraDetalle).count()

            print("\n" + "=" * 70)
            print("RESULTADOS DE RECUPERACION")
            print("=" * 70)
            print(f"\n  Detalles migrados: {detalles_migrados}")
            print(f"  Detalles que ya existian: {detalles_existentes}")
            print(f"  Total detalles en tabla: {nuevo_count}")
            print("\n[EXITO] Recuperacion completada exitosamente")

            return True

        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Error durante recuperacion: {str(e)}")
            import traceback

            traceback.print_exc()
            return False


if __name__ == "__main__":
    print("\nANALISIS DE DATOS FALTANTES EN ORDENES DE COMPRA")
    print("=" * 70)

    # Diagnosticar
    oc_con_datos, facdet_total = diagnosticar_datos()

    # Si hay facturas con orden de compra y detalles sin migrar
    with app.app_context():
        oc_detalles = db.session.query(OrdenCompraDetalle).count()

    if oc_con_datos > 0 and oc_detalles == 0:
        print(
            "\n\n[ALERTA] ENCONTRADO: Datos en facturas_detalle pero NO en ordenes_compra_detalle"
        )
        print("   Se procedera automaticamente con la recuperacion...")

        exito = recuperar_detalles_ordenes()

        if exito:
            print(
                "\n[EXITO] Los datos han sido recuperados. Ahora puede ejecutar nuevamente el reporte."
            )
    else:
        print(
            "\n[EXITO] No se requiere migracion - Los datos ya existen o son inconsistentes"
        )
