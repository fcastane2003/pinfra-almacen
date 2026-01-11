#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 1.3: VALIDACIÓN DE BALANCE FINANCIERO
Verifica consistencia entre facturas, requisiciones y margen de ganancia
"""

import logging
from datetime import datetime
from decimal import Decimal
from app import app, db
from src.models import Producto, Factura, Requisicion
from src.models.compras import FacturaDetalle
from src.models.requisiciones import RequisicionDetalle

# Desactivar logs de SQLAlchemy
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)


def validar_balance_financiero():
    """Valida que total_facturas y total_requisiciones sean consistentes"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("VALIDACION BALANCE FINANCIERO")
        print("=" * 80)
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # 1. Obtener totales de facturas
        facturas = Factura.query.filter_by(estado="Completada").all()
        total_facturas_compra = Decimal(0)
        total_cantidad_comprada = Decimal(0)

        for factura in facturas:
            for detalle in factura.detalles:
                cant = Decimal(str(detalle.cantidad or 0))
                precio = Decimal(str(detalle.precio_unitario or 0))
                total_facturas_compra += cant * precio
                total_cantidad_comprada += cant

        print(
            f"Total de Facturas de Compra Completadas: ${float(total_facturas_compra):.2f}"
        )
        print(f"Cantidad Total Comprada: {float(total_cantidad_comprada):.0f} unidades")
        print(f"Número de Facturas: {len(facturas)}\n")

        # 2. Obtener totales de requisiciones
        requisiciones = Requisicion.query.filter_by(estado="Completada").all()
        total_requisiciones = Decimal(0)
        total_cantidad_vendida = Decimal(0)

        for req in requisiciones:
            for detalle in req.detalles:
                cant = Decimal(
                    str(detalle.cantidad_entregada or detalle.cantidad_solicitada or 0)
                )
                precio = Decimal(
                    str(detalle.precio_venta or detalle.precio_unitario or 0)
                )
                total_requisiciones += cant * precio
                total_cantidad_vendida += cant

        print(f"Total de Requisiciones Completadas: ${float(total_requisiciones):.2f}")
        print(f"Cantidad Total Vendida: {float(total_cantidad_vendida):.0f} unidades")
        print(f"Número de Requisiciones: {len(requisiciones)}\n")

        # 3. Calcular margen
        margen_bruto = total_requisiciones - total_facturas_compra
        if total_facturas_compra > 0:
            margen_porcentaje = (margen_bruto / total_facturas_compra) * 100
        else:
            margen_porcentaje = Decimal(0)

        print("=" * 80)
        print("ANALISIS FINANCIERO:")
        print("=" * 80)
        print(f"Total Costo (Facturas): ${float(total_facturas_compra):.2f}")
        print(f"Total Ingreso (Requisiciones): ${float(total_requisiciones):.2f}")
        print(f"Margen Bruto: ${float(margen_bruto):.2f}")
        print(f"Margen Porcentual: {float(margen_porcentaje):.2f}%\n")

        # 4. Validar inventario vs movimientos
        print("=" * 80)
        print("VALIDACION INVENTARIO:")
        print("=" * 80)

        inventario_inconsistencias = []
        for producto in Producto.query.all():
            # Convertir stock_actual a Decimal
            stock_actual = Decimal(str(producto.stock_actual or 0))

            # Calcular inventario esperado
            cantidad_comprada_prod = Decimal(0)
            cantidad_vendida_prod = Decimal(0)

            # Facturas para este producto
            detalles_factura = FacturaDetalle.query.filter_by(
                producto_id=producto.id
            ).all()
            for df in detalles_factura:
                cantidad_comprada_prod += Decimal(str(df.cantidad or 0))

            # Requisiciones para este producto
            detalles_req = RequisicionDetalle.query.filter_by(
                producto_id=producto.id
            ).all()
            for dr in detalles_req:
                cantidad_vendida_prod += Decimal(
                    str(dr.cantidad_entregada or dr.cantidad_solicitada or 0)
                )

            inventario_esperado = cantidad_comprada_prod - cantidad_vendida_prod
            diferencia = abs(stock_actual - inventario_esperado)

            if diferencia > Decimal("0.01"):
                inventario_inconsistencias.append(
                    {
                        "producto_id": producto.id,
                        "nombre": producto.nombre,
                        "stock_actual": float(stock_actual),
                        "inventario_esperado": float(inventario_esperado),
                        "diferencia": float(diferencia),
                        "comprado": float(cantidad_comprada_prod),
                        "vendido": float(cantidad_vendida_prod),
                    }
                )

        if inventario_inconsistencias:
            print(
                f"ERROR: {len(inventario_inconsistencias)} inconsistencias detectadas\n"
            )
            for inc in inventario_inconsistencias[:5]:
                print(f"  {inc['nombre']} (ID: {inc['producto_id']})")
                print(f"    Stock actual: {inc['stock_actual']:.2f}")
                print(f"    Stock esperado: {inc['inventario_esperado']:.2f}")
                print(f"    Diferencia: {inc['diferencia']:.2f}")
                print(
                    f"    Comprado: {inc['comprado']:.0f}, Vendido: {inc['vendido']:.0f}\n"
                )
            if len(inventario_inconsistencias) > 5:
                print(f"  ... y {len(inventario_inconsistencias)-5} productos mas\n")
        else:
            print("OK: Inventario consistente para todos los productos\n")

        # 5. Validar sanidad de datos
        print("=" * 80)
        print("VALIDACION SANIDAD DE DATOS:")
        print("=" * 80)

        alertas = []

        # Detectar facturas sin detalles
        facturas_vacias = [f for f in Factura.query.all() if len(f.detalles) == 0]
        if facturas_vacias:
            alertas.append(f"WARN: {len(facturas_vacias)} facturas sin detalles")

        # Detectar requisiciones sin detalles
        requisiciones_vacias = [
            r for r in Requisicion.query.all() if len(r.detalles) == 0
        ]
        if requisiciones_vacias:
            alertas.append(
                f"WARN: {len(requisiciones_vacias)} requisiciones sin detalles"
            )

        # Detectar precios negativos
        precios_negativos_facturas = FacturaDetalle.query.filter(
            FacturaDetalle.precio_unitario < 0
        ).count()
        if precios_negativos_facturas > 0:
            alertas.append(
                f"ERROR: {precios_negativos_facturas} detalles de factura con precio negativo"
            )

        # Detectar cantidades negativas
        cantidades_negativas_req = RequisicionDetalle.query.filter(
            RequisicionDetalle.cantidad_solicitada < 0
        ).count()
        if cantidades_negativas_req > 0:
            alertas.append(
                f"ERROR: {cantidades_negativas_req} detalles de requisición con cantidad negativa"
            )

        if alertas:
            for alerta in alertas:
                print(alerta)
            print()
        else:
            print("OK: Todos los datos tienen valores válidos\n")

        # 6. Resumen final
        print("=" * 80)
        print("RESUMEN FINANCIERO:")
        print("=" * 80)
        print(f"Ingresos Total: ${float(total_requisiciones):.2f}")
        print(f"Costos Total: ${float(total_facturas_compra):.2f}")
        print(f"Utilidad Bruta: ${float(margen_bruto):.2f}")
        print(f"Margen Bruto: {float(margen_porcentaje):.2f}%")
        print(f"Inconsistencias Inventario: {len(inventario_inconsistencias)}")
        print(f"Alertas de Datos: {len(alertas)}")

        resultado_final = (
            "EXITOSA"
            if (
                len(inventario_inconsistencias) == 0
                and len(alertas) == 0
                and margen_porcentaje > 0
            )
            else "PARCIAL"
        )

        print("\n" + "=" * 80)
        if resultado_final == "EXITOSA":
            print("OK VALIDACION EXITOSA: BALANCE FINANCIERO CONSISTENTE")
        else:
            print("WARN VALIDACION CON ADVERTENCIAS: REVISAR DETALLES")
        print("=" * 80 + "\n")

        return {
            "resultado": resultado_final,
            "total_facturas": float(total_facturas_compra),
            "total_requisiciones": float(total_requisiciones),
            "margen_bruto": float(margen_bruto),
            "margen_porcentaje": float(margen_porcentaje),
            "inconsistencias_inventario": len(inventario_inconsistencias),
            "alertas_datos": len(alertas),
        }


if __name__ == "__main__":
    reporte = validar_balance_financiero()
    exit(0 if reporte["resultado"] == "EXITOSA" else 1)
