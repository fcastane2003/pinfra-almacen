"""
Análisis completo de discrepancias: Excel vs Base de Datos
"""

import openpyxl
import sys
import os
from app import app, db
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.compras import OrdenCompra, OrdenCompraDetalle
import json

# Suprimir logs de SQLAlchemy
import logging

logging.getLogger("sqlalchemy.engine").setLevel(logging.CRITICAL)

ARCHIVO_EXCEL = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\Inventario_COMPLETO.xlsx"

print("=" * 120)
print("ANÁLISIS COMPLETO DE DISCREPANCIAS - EXCEL vs BASE DE DATOS")
print("=" * 120)
print()

try:
    # Cargar Excel
    wb = openpyxl.load_workbook(ARCHIVO_EXCEL)
    ws = wb["Inventario"]

    # Leer datos del Excel (saltando las primeras 2 filas)
    datos_excel = {}
    for row_idx in range(3, ws.max_row + 1):
        sku = ws.cell(row_idx, 1).value
        if not sku:
            continue

        datos_excel[sku] = {
            "producto": ws.cell(row_idx, 2).value,
            "stock_actual": ws.cell(row_idx, 3).value,
            "inicial": ws.cell(row_idx, 4).value,
            "req_entre": ws.cell(row_idx, 5).value,
            "oc_inicial": ws.cell(row_idx, 6).value,
            "entregado": ws.cell(row_idx, 7).value,
            "disponible": ws.cell(row_idx, 8).value,
            "stock_real": ws.cell(row_idx, 9).value,
        }

    print(f"✓ Datos cargados del Excel: {len(datos_excel)} productos")
    print()

    # Conectar a base de datos
    with app.app_context():
        # Análisis 1: OC-INICIAL vs Base de Datos
        print("=" * 120)
        print("1. ANÁLISIS DE ÓRDENES DE COMPRA INICIALES")
        print("=" * 120)
        print()

        productos_db = {p.sku: p for p in Producto.query.all()}
        print(f"✓ Productos en base de datos: {len(productos_db)}")
        print()

        # Buscar órdenes de compra "iniciales" (las más antiguas o con estado Completada)
        oc_iniciales = (
            OrdenCompra.query.filter_by(estado="Completada")
            .order_by(OrdenCompra.fecha_orden)
            .limit(15)
            .all()
        )

        print(f"Órdenes de Compra más antiguas encontradas:")
        print("-" * 120)
        print(
            f"{'OC':<12} {'Proveedor':<35} {'Fecha':<15} {'Total Items':<15} {'Monto Total':<15}"
        )
        print("-" * 120)

        oc_items_totales = {}
        for oc in oc_iniciales:
            items_count = len(oc.detalles)
            total = sum(
                float(d.cantidad) * float(d.precio_unitario) for d in oc.detalles
            )
            oc_items_totales[oc.numero] = {
                "items": items_count,
                "total": total,
                "fecha": oc.fecha_orden,
                "proveedor": oc.proveedor.nombre if oc.proveedor else "N/A",
            }

            print(
                f"{oc.numero:<12} {(oc.proveedor.nombre if oc.proveedor else 'N/A'):<35} "
                f"{oc.fecha_orden.strftime('%d/%m/%Y'):<15} {items_count:<15} ${total:,.2f}"
            )

        print()
        print(
            f"Monto total en OC: ${sum(x['total'] for x in oc_items_totales.values()):,.2f}"
        )
        print()

        # Análisis 2: REQUISICIONES
        print("=" * 120)
        print("2. ANÁLISIS DE REQUISICIONES")
        print("=" * 120)
        print()

        req_entregadas = Requisicion.query.filter_by(estado="Entregada").all()
        print(f"Total de Requisiciones ENTREGADAS: {len(req_entregadas)}")
        print()

        # Análisis por producto
        req_por_sku = {}
        for req in req_entregadas:
            for det in req.detalles:
                sku = det.producto.sku if det.producto else "N/A"
                if sku not in req_por_sku:
                    req_por_sku[sku] = {
                        "producto": det.producto.nombre if det.producto else "N/A",
                        "solicitado": 0,
                        "entregado": 0,
                        "requisiciones": [],
                    }

                cant_sol = (
                    float(det.cantidad_solicitada) if det.cantidad_solicitada else 0
                )
                cant_ent = (
                    float(det.cantidad_entregada) if det.cantidad_entregada else 0
                )

                req_por_sku[sku]["solicitado"] += cant_sol
                req_por_sku[sku]["entregado"] += cant_ent
                req_por_sku[sku]["requisiciones"].append(
                    {
                        "numero": req.numero,
                        "fecha": (
                            req.fecha_entrega.strftime("%d/%m/%Y")
                            if req.fecha_entrega
                            else "N/A"
                        ),
                        "solicitado": cant_sol,
                        "entregado": cant_ent,
                    }
                )

        print(f"Productos con requisiciones entregadas: {len(req_por_sku)}")
        print()

        print("Resumen de requisiciones por producto (primeros 15):")
        print("-" * 120)
        print(
            f"{'SKU':<12} {'Producto':<45} {'Solicitado':<15} {'Entregado':<15} {'# REQ':<8}"
        )
        print("-" * 120)

        for idx, (sku, datos) in enumerate(list(req_por_sku.items())[:15]):
            print(
                f"{sku:<12} {datos['producto']:<45} {datos['solicitado']:<15.2f} {datos['entregado']:<15.2f} {len(datos['requisiciones']):<8}"
            )

        print()

        # Análisis 3: COMPARATIVA EXCEL vs BD
        print("=" * 120)
        print("3. COMPARATIVA EXCEL vs BASE DE DATOS - DISCREPANCIAS")
        print("=" * 120)
        print()

        discrepancias_detalladas = []

        for sku, excel_data in datos_excel.items():
            if sku not in productos_db:
                continue

            prod = productos_db[sku]
            stock_real_excel = excel_data["stock_real"]
            stock_actual_db = prod.stock_actual

            # Comparar
            try:
                stock_real_excel = float(stock_real_excel) if stock_real_excel else 0
                stock_actual_db = float(stock_actual_db) if stock_actual_db else 0
            except:
                continue

            diferencia = abs(stock_real_excel - stock_actual_db)

            if diferencia > 0.01:  # Hay discrepancia
                req_info = req_por_sku.get(
                    sku, {"solicitado": 0, "entregado": 0, "requisiciones": []}
                )

                discrepancias_detalladas.append(
                    {
                        "sku": sku,
                        "producto": excel_data["producto"],
                        "stock_actual_bd": stock_actual_db,
                        "stock_real_excel": stock_real_excel,
                        "diferencia": stock_real_excel - stock_actual_db,
                        "inicial_excel": excel_data["inicial"],
                        "oc_inicial_excel": excel_data["oc_inicial"],
                        "req_entre_excel": excel_data["req_entre"],
                        "entregado_excel": excel_data["entregado"],
                        "disponible_excel": excel_data["disponible"],
                        "req_entregadas_bd": req_info["entregado"],
                        "req_solicitadas_bd": req_info["solicitado"],
                        "requisiciones": req_info["requisiciones"],
                    }
                )

        print(f"Total de discrepancias encontradas: {len(discrepancias_detalladas)}")
        print()

        # Mostrar discrepancias
        print("DETALLE DE DISCREPANCIAS (Primeras 20):")
        print("-" * 140)
        print(
            f"{'SKU':<12} {'Producto':<35} {'Stock BD':<12} {'Stock REAL':<12} {'Diferencia':<12} {'Inicial':<10} {'OC-INICIAL':<10} {'REQ-ENTRE':<10}"
        )
        print("-" * 140)

        for disc in discrepancias_detalladas[:20]:
            print(
                f"{disc['sku']:<12} {str(disc['producto'])[:35]:<35} {disc['stock_actual_bd']:<12.2f} "
                f"{disc['stock_real_excel']:<12.2f} {disc['diferencia']:+<12.2f} {str(disc['inicial_excel']):<10} "
                f"{str(disc['oc_inicial_excel']):<10} {str(disc['req_entre_excel']):<10}"
            )

        print()

        # Guardar análisis detallado
        with open("discrepancias_detalladas.json", "w", encoding="utf-8") as f:
            json.dump(
                discrepancias_detalladas, f, indent=2, ensure_ascii=False, default=str
            )

        print("✓ Análisis guardado en 'discrepancias_detalladas.json'")
        print()

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
