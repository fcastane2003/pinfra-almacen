#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar estado de requisición REQ-230126-025
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle

with app.app_context():
    # Buscar la requisición por número
    req = Requisicion.query.filter_by(numero="REQ-230126-025").first()

    if not req:
        print("[ERROR] Requisición REQ-230126-025 no encontrada")
        sys.exit(1)

    print("\n" + "=" * 100)
    print("ESTADO DE REQUISICION REQ-230126-025")
    print("=" * 100 + "\n")

    print(f"ID: {req.id}")
    print(f"Numero: {req.numero}")
    print(
        f"Usuario Solicitante: {req.solicitante.nombre if req.solicitante else 'N/A'}"
    )
    print(f"Estado ACTUAL: '{req.estado}'")
    print(f"Estado VACIO?: {req.estado == ''}")
    print(f"Fecha Solicitud: {req.fecha_solicitud}")
    print(f"Fecha Entrega: {req.fecha_entrega}")

    print("\nDETALLES DE ENTREGA:")
    print("-" * 100)
    for idx, detalle in enumerate(req.detalles, 1):
        print(
            f"\n{idx}. {detalle.producto.nombre if detalle.producto else 'PRODUCTO NO ENCONTRADO'}"
        )
        print(f"   Cantidad Solicitada: {detalle.cantidad_solicitada}")
        print(f"   Cantidad Entregada: {detalle.cantidad_entregada}")
        print(f"   Observaciones: {detalle.observaciones}")

    print("\n" + "=" * 100)
    print("SOLUCION:")
    print("=" * 100)

    if req.estado is None or req.estado == "" or req.estado == "None":
        print("\n[!] PROBLEMA ENCONTRADO: El estado está NULL o vacío")
        print("\nActualizando el estado a 'Entregada'...\n")

        req.estado = "Entregada"
        db.session.commit()

        print(f"[OK] Estado actualizado a: '{req.estado}'")
        print("[OK] Cambios guardados en base de datos")
    elif req.estado == "Entregada":
        print(f"\n[OK] El estado ya es 'Entregada'")
        print("\nLa requisición puede ahora ser 'Recibida' por el solicitante")
    else:
        print(f"\n[?] El estado es: '{req.estado}'")
        print("\nEsto es un estado intermedio. Opciones:")
        print("1. Si fue entregada por almacén: cambiar a 'Entregada'")
        print("2. Si fue recibida por solicitante: cambiar a 'Recibida'")
        print("3. Si fue completada: cambiar a 'Completada'")

    print("\n" + "=" * 100 + "\n")
