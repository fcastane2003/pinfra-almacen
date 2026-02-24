#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar que los datos de ordenes de compra fueron recuperados correctamente
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import db, create_app
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.inventario import Producto
from openpyxl import load_workbook

app = create_app()


def verificar_datos():
    """Verifica los datos recuperados"""
    with app.app_context():
        print("\n" + "=" * 70)
        print("VERIFICACION DE DATOS RECUPERADOS")
        print("=" * 70)

        # Contar ordenes y detalles
        oc_count = db.session.query(OrdenCompra).count()
        ocdet_count = db.session.query(OrdenCompraDetalle).count()

        print(f"\nOrdenes de Compra: {oc_count}")
        print(f"Detalles de Ordenes: {ocdet_count}")
        print(f"\nEstado: {'[OK]' if ocdet_count > 0 else '[ERROR]'}")

        if ocdet_count > 0:
            print(f"\n[EXITO] Se recuperaron {ocdet_count} detalles de ordenes")

            # Mostrar detalles de algunas ordenes
            print("\n" + "-" * 70)
            print("MUESTRA DE ORDENES CON DETALLES")
            print("-" * 70)

            ordenes = db.session.query(OrdenCompra).limit(3).all()
            for oc in ordenes:
                print(f"\nOrden: {oc.numero}")
                print(f"  Detalles: {len(oc.detalles)}")
                for i, detalle in enumerate(oc.detalles[:3], 1):
                    print(
                        f"    {i}. {detalle.producto.nombre}: {detalle.cantidad} x ${detalle.costo_unitario}"
                    )
                if len(oc.detalles) > 3:
                    print(f"    ... y {len(oc.detalles) - 3} detalles mas")


def verificar_reporte():
    """Verifica los valores en el reporte"""
    print("\n" + "=" * 70)
    print("VERIFICACION DE REPORTE GENERADO")
    print("=" * 70)

    try:
        wb = load_workbook("reporte_inventario_cifras_v2.xlsx")
        ws = wb.active

        print(f"\nSheet: {ws.title}")
        print(f"Columnas: {', '.join([cell.value for cell in ws[1]])}")

        # Verificar que hay datos con OC-INICIAL
        print("\nMuestra de datos (primeros 5 productos):")
        print("-" * 70)

        for row in ws.iter_rows(min_row=2, max_row=6, values_only=True):
            if row[0]:  # Si hay producto
                print(
                    f"{row[0]:20} | OC-INICIAL: {row[1]} | OC/Facturas: {row[2]} | Requis: {row[3]} | Stock: {row[4]}"
                )

        # Contar productos con datos en OC-INICIAL
        oc_inicial_count = 0
        oc_facturas_count = 0

        for row in ws.iter_rows(min_row=2, values_only=True):
            if row[0]:  # Si hay producto
                if row[1] and row[1] > 0:
                    oc_inicial_count += 1
                if row[2] and row[2] > 0:
                    oc_facturas_count += 1

        print(f"\nProductos con OC-INICIAL > 0: {oc_inicial_count}")
        print(f"Productos con OC/Facturas > 0: {oc_facturas_count}")

        if oc_facturas_count > 0:
            print(f"\n[EXITO] El reporte ahora muestra datos de ordenes de compra!")

        wb.close()

    except Exception as e:
        print(f"[ERROR] al verificar reporte: {str(e)}")


if __name__ == "__main__":
    verificar_datos()
    verificar_reporte()

    print("\n" + "=" * 70)
    print("[RESUMEN] Recuperacion y verificacion completada")
    print("=" * 70 + "\n")
