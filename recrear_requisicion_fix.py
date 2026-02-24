#!/usr/bin/env python
"""
Script para eliminar la requisición corrupta REQ-190126-016 (ID 93)
y recrearla con los producto_id correctamente asignados
"""

from app import db, create_app
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.inventario import Producto
from datetime import datetime, date

# Datos de los 9 productos
productos_data = [
    ("PROD-028", 1),  # Fabuloso
    ("PROD-018", 1),  # Cloralex
    ("PROD-068", 1),  # Pino del Bosque
    ("PROD-037", 2),  # Guantes Rojo 8
    ("PROD-016", 1),  # Cepillo pelo de camello (vidrios)
    ("PROD-031", 1),  # Fibra Verde
    ("PROD-043", 1),  # Jabon para trastes (g)
    ("PROD-060", 1),  # Micro Fibra Azul
    ("PROD-085", 1),  # Jalador para vidrios con esponja
]

app = create_app()

with app.app_context():
    print("[*] VERIFICANDO PRODUCTOS EN BASE DE DATOS...")

    # Verificar que todos los productos existen
    productos_encontrados = {}
    for sku, cantidad in productos_data:
        prod = Producto.query.filter_by(sku=sku).first()
        if not prod:
            print(f"[ERROR] PRODUCTO NO ENCONTRADO: {sku}")
            exit(1)
        productos_encontrados[sku] = (prod.id, cantidad, prod.nombre)
        print(f"[OK] {sku}: ID={prod.id}, Nombre='{prod.nombre}', Cantidad={cantidad}")

    print("\n[*] ELIMINANDO REQUISICIÓN CORRUPTA REQ-190126-016...")

    # Buscar y eliminar la requisición
    req = Requisicion.query.filter_by(numero="REQ-190126-016").first()
    if req:
        print(f"  [OK] Encontrada ID: {req.id}")
        print(f"  [OK] Total detalles a eliminar: {len(req.detalles)}")

        # Eliminar todos los detalles
        for detalle in req.detalles:
            db.session.delete(detalle)

        # Eliminar la requisición
        db.session.delete(req)
        db.session.commit()
        print("  [OK] Requisición eliminada correctamente")
    else:
        print("  [WARN] No encontrada (ya fue eliminada?)")

    print("\n[*] CREANDO NUEVA REQUISICIÓN REQ-190126-016...")

    # Crear nueva requisición
    nueva_req = Requisicion(
        numero="REQ-190126-016",
        estado="Pendiente",
        fecha_solicitud=date(2026, 1, 19),
        observaciones="Requisición recreada con datos correctos",
        solicitante_id=13,
    )

    db.session.add(nueva_req)
    db.session.flush()  # Para obtener el ID

    print(f"  [OK] Requisición creada con ID: {nueva_req.id}")

    # Agregar los 9 detalles con producto_id correcto
    for idx, (sku, cantidad) in enumerate(productos_data):
        prod_id, _, nombre = productos_encontrados[sku]

        detalle = RequisicionDetalle(
            requisicion_id=nueva_req.id,
            producto_id=prod_id,
            cantidad_solicitada=cantidad,
            cantidad_entregada=0,
            observaciones=f"Detalle recreado correctamente",
        )

        db.session.add(detalle)
        print(f"  [OK] D{idx}: {sku} (ID={prod_id}) - {nombre} - Cant: {cantidad}")

    db.session.commit()

    print("\n[*] VERIFICANDO NUEVA REQUISICIÓN...")

    req_nueva = Requisicion.query.filter_by(numero="REQ-190126-016").first()
    print(f"  [OK] Requisición ID: {req_nueva.id}")
    print(f"  [OK] Estado: {req_nueva.estado}")
    print(f"  [OK] Detalles: {len(req_nueva.detalles)}")

    for idx, d in enumerate(req_nueva.detalles):
        prod = d.producto
        print(
            f"    D{idx}: producto_id={d.producto_id} [OK], {prod.sku} - {prod.nombre}"
        )

    print("\n[SUCCESS] REQUISICION RECREADA EXITOSAMENTE!")
