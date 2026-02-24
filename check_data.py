#!/usr/bin/env python
# -*- coding: utf-8 -*-

from src import db, create_app
from src.models.inventario import Producto, Lote, Ubicacion
from src.models.compras import Proveedor
from src.models.requisiciones import Requisicion

app = create_app()

with app.app_context():
    print("=" * 60)
    print("DATOS ACTUALES EN LA BASE DE DATOS")
    print("=" * 60)

    productos = db.session.query(Producto).all()
    lotes = db.session.query(Lote).all()
    ubicaciones = db.session.query(Ubicacion).all()
    proveedores = db.session.query(Proveedor).all()
    requisiciones = db.session.query(Requisicion).all()

    print(f"\nProductos: {len(productos)}")
    for p in productos:
        print(f"  - {p.sku}: {p.nombre}")

    print(f"\nLotes: {len(lotes)}")
    if len(lotes) <= 5:
        for l in lotes:
            print(f"  - {l.codigo_lote}: {l.cantidad_disponible} unidades")
    else:
        print(f"  (Primeros 5 de {len(lotes)})")
        for l in lotes[:5]:
            print(f"  - {l.codigo_lote}: {l.cantidad_disponible} unidades")

    print(f"\nUbicaciones: {len(ubicaciones)}")
    for u in ubicaciones:
        print(f"  - {u.codigo}: {u.nombre}")

    print(f"\nProveedores: {len(proveedores)}")
    for prov in proveedores:
        print(f"  - {prov.codigo}: {prov.nombre}")

    print(f"\nRequisiciones: {len(requisiciones)}")
    if len(requisiciones) > 0:
        print("  ⚠️ DATOS REALES ENCONTRADOS")
        for r in requisiciones[:3]:
            print(f"    - REQ #{r.numero_requisicion}: {r.descripcion}")
    else:
        print("  ⚠️ SIN DATOS")

    print("\n" + "=" * 60)
