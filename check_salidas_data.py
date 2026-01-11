#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar datos de salidas en la base de datos
"""
from app import app, db
from src.models import (
    DistribucionSalidasLote,
    Requisicion,
    RequisicionDetalle,
    Usuario,
    TrazabilidadLotesFifo,
)
from sqlalchemy import desc

with app.app_context():
    # Salidas para producto 65
    distribuciones = (
        db.session.query(
            DistribucionSalidasLote, Requisicion, RequisicionDetalle, Usuario
        )
        .join(
            RequisicionDetalle,
            DistribucionSalidasLote.requisicion_detalle_id == RequisicionDetalle.id,
        )
        .join(Requisicion, RequisicionDetalle.requisicion_id == Requisicion.id)
        .join(Usuario, Requisicion.solicitante_id == Usuario.id)
        .filter(RequisicionDetalle.producto_id == 65)
        .order_by(desc(DistribucionSalidasLote.fecha_asignacion))
        .limit(5)
        .all()
    )

    print("=== SALIDAS PARA PRODUCTO 65 ===\n")
    for i, (dist, req, req_det, usuario) in enumerate(distribuciones, 1):
        print(f"{i}. Distribución #{dist.id}")
        print(f"   Fecha Asignación: {dist.fecha_asignacion}")
        print(f"   Requisición Número: {req.numero}")
        print(f"   Requisición Fecha Solicitud: {req.fecha_solicitud}")
        print(f"   Requisición Fecha Entrega: {req.fecha_entrega}")
        print(f"   Usuario: {usuario.nombre}")
        print(f"   Cantidad: {dist.cantidad_asignada}")
        print(f"   Lote: {dist.lote.numero_lote if dist.lote else 'N/A'}")
        print()
