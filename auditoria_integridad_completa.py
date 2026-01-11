#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 1.4: AUDITORÍA COMPLETA DE INTEGRIDAD
Valida integridad referencial, rangos, duplicados y consistencia de fechas
"""

import logging
from datetime import datetime
from decimal import Decimal
from app import app, db
from src.models import (
    Producto,
    Factura,
    Requisicion,
    Usuario,
    Proveedor,
    TrazabilidadLotesFifo,
)
from src.models.compras import FacturaDetalle, OrdenCompra
from src.models.requisiciones import RequisicionDetalle

# Desactivar logs de SQLAlchemy
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)


def auditoria_integridad():
    """Auditoría exhaustiva de integridad de datos"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("AUDITORIA COMPLETA DE INTEGRIDAD")
        print("=" * 80)
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        problemas = []
        advertencias = []

        # 1. INTEGRIDAD REFERENCIAL
        print("=" * 80)
        print("1. VALIDACION INTEGRIDAD REFERENCIAL:")
        print("=" * 80)

        # Verificar FacturaDetalle sin producto válido
        detalles_sin_producto = FacturaDetalle.query.filter(
            ~FacturaDetalle.producto_id.in_(db.session.query(Producto.id))
        ).count()
        if detalles_sin_producto > 0:
            problemas.append(
                f"ERROR: {detalles_sin_producto} detalles de factura sin producto válido"
            )
            print(
                f"ERROR: {detalles_sin_producto} detalles de factura sin producto válido"
            )
        else:
            print("OK: Todos los detalles de factura tienen producto válido")

        # Verificar RequisicionDetalle sin producto válido
        req_detalles_sin_producto = RequisicionDetalle.query.filter(
            ~RequisicionDetalle.producto_id.in_(db.session.query(Producto.id))
        ).count()
        if req_detalles_sin_producto > 0:
            problemas.append(
                f"ERROR: {req_detalles_sin_producto} detalles de requisición sin producto válido"
            )
            print(
                f"ERROR: {req_detalles_sin_producto} detalles de requisición sin producto válido"
            )
        else:
            print("OK: Todos los detalles de requisición tienen producto válido")

        # Verificar TrazabilidadLotesFifo sin producto válido
        lotes_sin_producto = TrazabilidadLotesFifo.query.filter(
            ~TrazabilidadLotesFifo.producto_id.in_(db.session.query(Producto.id))
        ).count()
        if lotes_sin_producto > 0:
            problemas.append(
                f"ERROR: {lotes_sin_producto} lotes FIFO sin producto válido"
            )
            print(f"ERROR: {lotes_sin_producto} lotes FIFO sin producto válido")
        else:
            print("OK: Todos los lotes FIFO tienen producto válido")

        # Verificar Facturas sin proveedor válido
        facturas_sin_proveedor = Factura.query.filter(
            ~Factura.proveedor_id.in_(db.session.query(Proveedor.id))
        ).count()
        if facturas_sin_proveedor > 0:
            problemas.append(
                f"ERROR: {facturas_sin_proveedor} facturas sin proveedor válido"
            )
            print(f"ERROR: {facturas_sin_proveedor} facturas sin proveedor válido")
        else:
            print("OK: Todas las facturas tienen proveedor válido")

        print()

        # 2. VALIDACION DE RANGOS
        print("=" * 80)
        print("2. VALIDACION DE RANGOS:")
        print("=" * 80)

        # Stock negativo
        productos_stock_negativo = Producto.query.filter(
            Producto.stock_actual < 0
        ).all()
        if productos_stock_negativo:
            msg = f"WARN: {len(productos_stock_negativo)} productos con stock negativo"
            advertencias.append(msg)
            print(msg)
            for p in productos_stock_negativo[:3]:
                print(f"  - {p.nombre}: {p.stock_actual}")
        else:
            print("OK: Ningún producto con stock negativo")

        # Costo negativo
        productos_costo_negativo = Producto.query.filter(
            Producto.costo_promedio < 0
        ).all()
        if productos_costo_negativo:
            msg = f"ERROR: {len(productos_costo_negativo)} productos con costo negativo"
            problemas.append(msg)
            print(msg)
        else:
            print("OK: Ningún producto con costo negativo")

        # Stock > máximo permitido
        productos_stock_exceso = Producto.query.filter(
            (Producto.stock_actual > Producto.stock_maximo)
            & (Producto.stock_maximo > 0)
        ).all()
        if productos_stock_exceso:
            msg = f"WARN: {len(productos_stock_exceso)} productos exceden stock máximo"
            advertencias.append(msg)
            print(msg)
        else:
            print("OK: Ningún producto excede stock máximo")

        # Stock < mínimo
        productos_stock_bajo = Producto.query.filter(
            (Producto.stock_actual < Producto.stock_minimo)
            & (Producto.stock_minimo > 0)
        ).all()
        if productos_stock_bajo:
            msg = f"WARN: {len(productos_stock_bajo)} productos bajo stock mínimo"
            advertencias.append(msg)
            print(msg)
        else:
            print("OK: Ningún producto bajo stock mínimo")

        print()

        # 3. VALIDACION DE DUPLICADOS
        print("=" * 80)
        print("3. VALIDACION DE DUPLICADOS:")
        print("=" * 80)

        # SKU duplicados
        skus = (
            db.session.query(Producto.sku, db.func.count(Producto.id))
            .group_by(Producto.sku)
            .having(db.func.count(Producto.id) > 1)
            .all()
        )
        if skus:
            msg = f"ERROR: {len(skus)} SKUs duplicados"
            problemas.append(msg)
            print(msg)
            for sku, count in skus[:3]:
                print(f"  - SKU '{sku}': {count} productos")
        else:
            print("OK: Ningún SKU duplicado")

        # Números de factura duplicados
        facturas_dup = (
            db.session.query(Factura.numero_factura, db.func.count(Factura.id))
            .group_by(Factura.numero_factura)
            .having(db.func.count(Factura.id) > 1)
            .all()
        )
        if facturas_dup:
            msg = f"ERROR: {len(facturas_dup)} números de factura duplicados"
            problemas.append(msg)
            print(msg)
        else:
            print("OK: Números de factura únicos")

        # Números de requisición duplicados
        requisiciones_dup = (
            db.session.query(Requisicion.numero, db.func.count(Requisicion.id))
            .group_by(Requisicion.numero)
            .having(db.func.count(Requisicion.id) > 1)
            .all()
        )
        if requisiciones_dup:
            msg = f"ERROR: {len(requisiciones_dup)} números de requisición duplicados"
            problemas.append(msg)
            print(msg)
        else:
            print("OK: Números de requisición únicos")

        print()

        # 4. CONSISTENCIA DE FECHAS
        print("=" * 80)
        print("4. CONSISTENCIA DE FECHAS:")
        print("=" * 80)

        # Facturas con fecha de recepción anterior a fecha de factura
        facturas_fecha_inconsistente = Factura.query.filter(
            Factura.fecha_recepcion < Factura.fecha_factura
        ).all()
        if facturas_fecha_inconsistente:
            msg = f"WARN: {len(facturas_fecha_inconsistente)} facturas con recepción antes de facturación"
            advertencias.append(msg)
            print(msg)
        else:
            print("OK: Fechas de facturas consistentes")

        # Requisiciones con fecha de entrega antes de aprobación
        requisiciones_fecha_inconsistente = Requisicion.query.filter(
            (Requisicion.fecha_entrega < Requisicion.fecha_aprobacion)
            & (Requisicion.fecha_aprobacion.isnot(None))
            & (Requisicion.fecha_entrega.isnot(None))
        ).all()
        if requisiciones_fecha_inconsistente:
            msg = f"WARN: {len(requisiciones_fecha_inconsistente)} requisiciones con entrega antes de aprobación"
            advertencias.append(msg)
            print(msg)
        else:
            print("OK: Fechas de requisiciones consistentes")

        # Registros con fecha futura
        from datetime import datetime as dt

        hoy = dt.now().date()
        facturas_futuro = Factura.query.filter(Factura.fecha_factura > hoy).count()
        if facturas_futuro > 0:
            msg = f"WARN: {facturas_futuro} facturas con fecha futura"
            advertencias.append(msg)
            print(msg)

        requisiciones_futuro = Requisicion.query.filter(
            Requisicion.fecha_solicitud > hoy
        ).count()
        if requisiciones_futuro > 0:
            msg = f"WARN: {requisiciones_futuro} requisiciones con fecha futura"
            advertencias.append(msg)
            print(msg)

        if facturas_futuro == 0 and requisiciones_futuro == 0:
            print("OK: Ningún registro con fecha futura")

        print()

        # 5. VALIDACION LOTES FIFO
        print("=" * 80)
        print("5. VALIDACION LOTES FIFO:")
        print("=" * 80)

        # Lotes con estado inválido
        estados_validos = ["Disponible", "Parcial", "Agotado"]
        lotes_estado_invalido = TrazabilidadLotesFifo.query.filter(
            ~TrazabilidadLotesFifo.estado.in_(estados_validos)
        ).count()
        if lotes_estado_invalido > 0:
            msg = f"ERROR: {lotes_estado_invalido} lotes con estado inválido"
            problemas.append(msg)
            print(msg)
        else:
            print(
                "OK: Todos los lotes tienen estado válido (Disponible/Parcial/Agotado)"
            )

        # Lotes con cantidad <= 0
        lotes_cantidad_invalida = TrazabilidadLotesFifo.query.filter(
            (TrazabilidadLotesFifo.cantidad_disponible <= 0)
            & (TrazabilidadLotesFifo.estado == "Disponible")
        ).count()
        if lotes_cantidad_invalida > 0:
            msg = f"WARN: {lotes_cantidad_invalida} lotes 'Disponible' con cantidad 0"
            advertencias.append(msg)
            print(msg)
        else:
            print("OK: Lotes 'Disponible' tienen cantidad > 0")
        print()

        # 6. RESUMEN FINAL
        print("=" * 80)
        print("RESUMEN AUDITORIA:")
        print("=" * 80)
        print(f"Total Errores Críticos: {len(problemas)}")
        print(f"Total Advertencias: {len(advertencias)}")
        print(f"Productos: {Producto.query.count()}")
        print(f"Facturas: {Factura.query.count()}")
        print(f"Requisiciones: {Requisicion.query.count()}")
        print(f"Lotes FIFO: {TrazabilidadLotesFifo.query.count()}")

        if problemas:
            print("\n⚠️  PROBLEMAS ENCONTRADOS:")
            for p in problemas:
                print(f"  - {p}")

        if advertencias:
            print("\n[!] ADVERTENCIAS:")
            for a in advertencias[:5]:
                print(f"  - {a}")
            if len(advertencias) > 5:
                print(f"  ... y {len(advertencias)-5} advertencias más")

        print("\n" + "=" * 80)
        if len(problemas) == 0:
            print("[OK] AUDITORIA EXITOSA: INTEGRIDAD 100% VALIDADA")
            resultado = "EXITOSA"
        else:
            print("[ERROR] AUDITORIA CON PROBLEMAS: REQUIERE CORRECCIÓN")
            resultado = "CON_PROBLEMAS"
        print("=" * 80 + "\n")

        return {
            "resultado": resultado,
            "total_errores": len(problemas),
            "total_advertencias": len(advertencias),
            "errores": problemas,
            "advertencias": advertencias,
        }


if __name__ == "__main__":
    reporte = auditoria_integridad()
    exit(0 if reporte["resultado"] == "EXITOSA" else 1)
