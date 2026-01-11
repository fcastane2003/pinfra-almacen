#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para generar datos de trazabilidad FIFO de prueba
"""
import sys
from datetime import datetime, timedelta
from app import app, db
from src.models.inventario import (
    Producto,
    TrazabilidadLotesFIFO,
    DistribucionSalidasLote,
)
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.contactos import Proveedor


def generar_datos_trazabilidad():
    """Generar datos de trazabilidad FIFO para los primeros 3 productos"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("GENERANDO DATOS DE TRAZABILIDAD FIFO")
        print("=" * 80)

        # Obtener primeros 3 productos
        productos = db.session.query(Producto).limit(3).all()

        if not productos:
            print("❌ No hay productos en la BD")
            return

        print(f"\n✅ Encontrados {len(productos)} productos")

        # Obtener un proveedor
        proveedor = db.session.query(Proveedor).first()
        if not proveedor:
            print("❌ No hay proveedores en la BD")
            return

        print(f"✅ Proveedor por defecto: {proveedor.nombre}")

        # Para cada producto, crear lotes
        for producto in productos:
            print(f"\n📦 Procesando producto: {producto.nombre} (ID: {producto.id})")

            # Crear 3 lotes para este producto
            for i in range(1, 4):
                fecha_entrada = datetime.now() - timedelta(
                    days=(4 - i) * 10
                )  # Últimas 3 semanas
                cantidad = 100 + (i * 50)

                lote = TrazabilidadLotesFIFO(
                    producto_id=producto.id,
                    numero_lote=f"LOTE-{producto.id}-{i:03d}",
                    cantidad_inicial=cantidad,
                    cantidad_disponible=cantidad - (i * 20),  # Algunas distribuidas
                    cantidad_distribuida=i * 20,
                    fecha_entrada=fecha_entrada,
                    proveedor_id=proveedor.id,
                    estado="Disponible" if (cantidad - (i * 20)) > 0 else "Agotado",
                )
                db.session.add(lote)
                print(f"  ✓ Lote {i}: {lote.numero_lote} - {cantidad} unidades")

        db.session.commit()
        print("\n✅ Datos de trazabilidad generados exitosamente")
        print("=" * 80 + "\n")


if __name__ == "__main__":
    generar_datos_trazabilidad()
