#!/usr/bin/env python
from app import app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle
from datetime import datetime

with app.app_context():
    # Crear requisiciones de prueba para usuarios Auxiliar
    auxiliares = [10, 11, 12, 13]  # patricia, rodrigo, rosa, sara

    for i, solicitante_id in enumerate(auxiliares, 1):
        # Crear requisicion
        req = Requisicion(
            numero=f"REQ-070226-{i:03d}",
            solicitante_id=solicitante_id,
            estado="Pendiente",
            descripcion=f"Solicitud de prueba #{i}",
            comentarios="Creada para verificar acceso",
            fecha_solicitud=datetime.now(),
            urgencia="Normal",
        )
        db.session.add(req)
        db.session.flush()

        # Agregar detalles
        detalle = DetalleRequisicion(
            requisicion_id=req.id,
            articulo="Papel bond",
            cantidad=10,
            unidad="Resmas",
            descripcion="Papel bond blanco A4 80gr",
            presupuesto_estimado=500.00,
            notas="Stock urgente",
        )
        db.session.add(detalle)

    db.session.commit()
    print("✅ 4 requisiciones de prueba creadas:")

    # Verificar
    reqs = Requisicion.query.all()
    for req in reqs:
        print(f"  - {req.numero}: Usuario {req.solicitante_id}, Estado: {req.estado}")
