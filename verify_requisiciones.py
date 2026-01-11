#!/usr/bin/env python
"""
Verificar las requisiciones creadas en 2026
"""
from datetime import datetime
from app import create_app, db
from src.models.requisiciones import Requisicion

app = create_app()
with app.app_context():
    # Contar todas las requisiciones en 2026
    requisiciones_2026 = Requisicion.query.filter(
        Requisicion.fecha_solicitud >= datetime(2026, 1, 1),
        Requisicion.fecha_solicitud < datetime(2027, 1, 1),
    ).all()

    print("\n" + "=" * 70)
    print(f"REQUISICIONES EN 2026: {len(requisiciones_2026)} TOTAL")
    print("=" * 70 + "\n")

    # Mostrar las últimas 10
    for req in requisiciones_2026[-10:]:
        print(
            f"ID: {req.id:3d} | Número: {req.numero:20s} | Estado: {req.estado:10s} | Fecha: {req.fecha_solicitud.strftime('%d/%m/%Y %H:%M:%S')}"
        )

    print("\n" + "=" * 70 + "\n")
