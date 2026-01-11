#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script para generar datos de trazabilidad FIFO de prueba"""
from datetime import datetime, timedelta
from app import app, db
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.models.compras import Proveedor, OrdenCompra


def generar_datos_trazabilidad():
    with app.app_context():
        print("\n" + "=" * 80)
        print("GENERANDO DATOS DE TRAZABILIDAD FIFO")
        print("=" * 80)

        # Obtener primeros 3 productos
        productos = db.session.query(Producto).limit(3).all()

        if not productos:
            print("[ERROR] No hay productos en la BD")
            return

        print(f"\n[OK] Encontrados {len(productos)} productos")

        # Obtener un proveedor
        proveedor = db.session.query(Proveedor).first()
        if not proveedor:
            print("[ERROR] No hay proveedores en la BD")
            return

        print(f"[OK] Proveedor por defecto: {proveedor.nombre}")

        # Para cada producto, crear lotes
        for producto in productos:
            print(f"\n[*] Procesando: {producto.nombre} (ID: {producto.id})")

            # Crear 3 lotes para este producto
            for i in range(1, 4):
                fecha_entrada = datetime.now() - timedelta(days=(4 - i) * 10)
                cantidad = 100 + (i * 50)
                numero_oc = f"OC-{producto.id}-{i}"

                # Obtener o crear OC
                oc = db.session.query(OrdenCompra).filter_by(numero=numero_oc).first()
                if not oc:
                    oc = OrdenCompra(
                        numero=numero_oc,
                        proveedor_id=proveedor.id,
                        fecha_creacion=fecha_entrada,
                        fecha_estimada_entrega=fecha_entrada + timedelta(days=30),
                        estado="Recibida",
                        total=cantidad * 100,
                        creado_por_id=1,
                    )
                    db.session.add(oc)
                    db.session.flush()

                lote = TrazabilidadLotesFifo(
                    producto_id=producto.id,
                    orden_compra_id=oc.id,
                    numero_lote=f"LOTE-{producto.id}-{i:03d}",
                    cantidad_inicial=cantidad,
                    cantidad_disponible=cantidad - (i * 20),
                    cantidad_distribuida=i * 20,
                    fecha_entrada=fecha_entrada,
                    proveedor_id=proveedor.id,
                    estado="Disponible" if (cantidad - (i * 20)) > 0 else "Agotado",
                )
                db.session.add(lote)
                print(f"    [+] Lote {i}: {lote.numero_lote} - {cantidad} unidades")

        db.session.commit()
        print("\n[OK] Datos de trazabilidad generados exitosamente")
        print("=" * 80 + "\n")


if __name__ == "__main__":
    generar_datos_trazabilidad()
