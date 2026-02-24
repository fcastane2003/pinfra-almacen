#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ANÁLISIS DE DISCREPANCIA: ÓRDENES DE COMPRA vs FACTURAS
========================================================

Investiga por qué hay diferencia entre:
- Órdenes de Compra: 12 × $199,156.51
- Facturas Registradas: 12 × $171,686.65
- Diferencia: $27,469.86

Objetivo:
- Identificar órdenes sin facturas
- Identificar diferencias de monto por orden
- Sugerir correcciones
"""

from app import app
from src.models.compras import OrdenCompra, Factura, Proveedor


def analizar_discrepancia():
    """Analiza la discrepancia entre órdenes y facturas"""

    print("\n" + "=" * 100)
    print("ANÁLISIS DE DISCREPANCIA: ÓRDENES DE COMPRA vs FACTURAS")
    print("=" * 100)

    with app.app_context():
        # 1. Cargar datos
        print("\n[1] CARGANDO DATOS...")
        ordenes = OrdenCompra.query.all()
        facturas = Factura.query.all()

        print(f"   [OK] Ordenes de Compra cargadas: {len(ordenes)}")
        print(f"   [OK] Facturas cargadas: {len(facturas)}")

        # 2. Calcular totales
        print("\n[2] CÁLCULO DE TOTALES...")

        total_ordenes_sin_iva = sum(float(o.total or 0) for o in ordenes)
        total_ordenes_con_iva = total_ordenes_sin_iva * 1.16

        total_facturas_sin_iva = sum(float(f.total or 0) for f in facturas)
        total_facturas_con_iva = total_facturas_sin_iva * 1.16

        print(f"\n   ÓRDENES DE COMPRA:")
        print(f"   - Cantidad: {len(ordenes)}")
        print(f"   - Total (SIN IVA): ${total_ordenes_sin_iva:,.2f}")
        print(f"   - Total (CON IVA): ${total_ordenes_con_iva:,.2f}")
        print(f"   - IVA 16%: ${total_ordenes_con_iva - total_ordenes_sin_iva:,.2f}")

        print(f"\n   FACTURAS REGISTRADAS:")
        print(f"   - Cantidad: {len(facturas)}")
        print(f"   - Total (SIN IVA): ${total_facturas_sin_iva:,.2f}")
        print(f"   - Total (CON IVA): ${total_facturas_con_iva:,.2f}")
        print(f"   - IVA 16%: ${total_facturas_con_iva - total_facturas_sin_iva:,.2f}")

        diferencia = total_ordenes_con_iva - total_facturas_con_iva
        porcentaje = (
            (abs(diferencia) / total_ordenes_con_iva * 100)
            if total_ordenes_con_iva > 0
            else 0
        )

        print(f"\n   DISCREPANCIA:")
        print(f"   - Diferencia (CON IVA): ${diferencia:,.2f}")
        print(f"   - Porcentaje: {porcentaje:.2f}%")

        # 3. Órdenes sin facturas
        print("\n[3] ÓRDENES SIN FACTURAS ASOCIADAS...")
        ordenes_set = {o.id for o in ordenes}
        facturas_orden_ids = {f.orden_compra_id for f in facturas if f.orden_compra_id}
        ordenes_sin_factura = [o for o in ordenes if o.id not in facturas_orden_ids]

        print(f"   - Órdenes sin factura: {len(ordenes_sin_factura)}")

        if ordenes_sin_factura:
            total_ordenes_sin_factura = sum(
                float(o.total or 0) for o in ordenes_sin_factura
            )
            total_ordenes_sin_factura_iva = total_ordenes_sin_factura * 1.16

            print(f"\n   DETALLE:")
            for o in ordenes_sin_factura:
                print(
                    f"   - {o.numero} | Proveedor: {o.proveedor.nombre if o.proveedor else 'N/A':20} | "
                    f"Total: ${float(o.total or 0):,.2f} | Estado: {o.estado}"
                )

            print(f"\n   SUBTOTAL ÓRDENES SIN FACTURA:")
            print(f"   - SIN IVA: ${total_ordenes_sin_factura:,.2f}")
            print(f"   - CON IVA: ${total_ordenes_sin_factura_iva:,.2f}")
        else:
            print("   [OK] TODAS las ordenes tienen facturas asociadas")

        # 4. Órdenes con facturas - Comparar montos
        print("\n[4] ÓRDENES CON FACTURAS - COMPARACIÓN DE MONTOS...")

        discrepancias_monto = []
        for o in ordenes:
            factura = next((f for f in facturas if f.orden_compra_id == o.id), None)
            if factura:
                monto_orden = float(o.total or 0)
                monto_factura = float(factura.total or 0)
                diferencia_monto = monto_factura - monto_orden

                if diferencia_monto != 0:
                    discrepancias_monto.append(
                        {
                            "orden": o,
                            "factura": factura,
                            "diff": diferencia_monto,
                            "pct": (
                                (abs(diferencia_monto) / monto_orden * 100)
                                if monto_orden > 0
                                else 0
                            ),
                        }
                    )

        if discrepancias_monto:
            print(f"   - Órdenes con DIFERENCIA de monto: {len(discrepancias_monto)}")
            print("\n   DETALLE (Ordenado por diferencia absoluta):")

            discrepancias_monto.sort(key=lambda x: abs(x["diff"]), reverse=True)

            for d in discrepancias_monto:
                o = d["orden"]
                f = d["factura"]
                print(f"\n   Orden: {o.numero}")
                print(f"   - Proveedor: {o.proveedor.nombre if o.proveedor else 'N/A'}")
                print(f"   - Monto Orden: ${float(o.total or 0):,.2f}")
                print(f"   - Monto Factura: ${float(f.total or 0):,.2f}")
                print(f"   - Diferencia: ${d['diff']:,.2f} ({d['pct']:.2f}%)")
                print(
                    f"   - Tipo: {'FACTURA > ORDEN' if d['diff'] > 0 else 'FACTURA < ORDEN'}"
                )
                print(f"   - Estado Orden: {o.estado} | Estado Factura: {f.estado}")
        else:
            print("   [OK] TODOS los montos coinciden exactamente")

        # 5. Resumen y recomendaciones
        print("\n[5] RESUMEN Y ANÁLISIS...")

        raiz_discrepancia = []

        if ordenes_sin_factura:
            total_sin_factura = sum(
                float(o.total or 0) * 1.16 for o in ordenes_sin_factura
            )
            raiz_discrepancia.append(
                {
                    "tipo": "Órdenes sin factura",
                    "monto": total_sin_factura,
                    "detalle": f"{len(ordenes_sin_factura)} órdenes sin factura asociada",
                }
            )

        if discrepancias_monto:
            total_diferencias = sum(abs(d["diff"]) * 1.16 for d in discrepancias_monto)
            raiz_discrepancia.append(
                {
                    "tipo": "Diferencias de monto",
                    "monto": total_diferencias,
                    "detalle": f"{len(discrepancias_monto)} órdenes con montos diferentes",
                }
            )

        print("\n   RAÍCES IDENTIFICADAS:")
        for i, raiz in enumerate(raiz_discrepancia, 1):
            print(f"   {i}. {raiz['tipo']}")
            print(f"      Impacto: ${raiz['monto']:,.2f} (con IVA)")
            print(f"      Detalle: {raiz['detalle']}")

        if not raiz_discrepancia:
            print("   [!] No se identificaron raices claras de la discrepancia")
            print("   Analisis: Los montos COINCIDEN perfectamente")

        # 6. Recomendaciones
        print("\n[6] RECOMENDACIONES...")
        print("\n   ACCIONES INMEDIATAS:")

        if ordenes_sin_factura:
            print(
                f"   1. Contactar proveedores para {len(ordenes_sin_factura)} órdenes pendientes"
            )
            print(f"   2. Actualizar estado de órdenes canceladas o devueltas")
            print(f"   3. Registrar facturas pendientes")

        if discrepancias_monto:
            print(
                f"   4. Revisar {len(discrepancias_monto)} órdenes con diferencia de monto"
            )
            print(f"   5. Validar contra documentos originales")
            print(f"   6. Ajustar montos si corresponde")

        print(f"\n   MEJORAS A IMPLEMENTAR:")
        print(f"   - Validación automática orden ↔ factura")
        print(f"   - Alertas para discrepancias > 5%")
        print(f"   - Dashboard de reconciliación")
        print(f"   - Auditoría mensual automatizada")

        print("\n" + "=" * 100)


if __name__ == "__main__":
    analizar_discrepancia()
