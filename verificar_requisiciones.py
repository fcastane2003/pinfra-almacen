#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verificar requisiciones actuales"""

from src.models import db
from src.models.requisiciones import Requisicion
from app import create_app
from datetime import datetime

app = create_app()

with app.app_context():
    requisiciones = Requisicion.query.order_by(Requisicion.numero).all()

    print("\n" + "=" * 80)
    print("REQUISICIONES ACTUALES")
    print("=" * 80)
    print(f"Total: {len(requisiciones)}\n")

    print(f"{'ID':<5} {'NÚMERO':<20} {'ESTADO':<15} {'FECHA':<12} {'USUARIO':<30}")
    print("-" * 80)

    for r in requisiciones:
        usuario = r.solicitante.nombre if r.solicitante else "N/A"
        fecha = r.fecha_solicitud.strftime("%d/%m/%Y") if r.fecha_solicitud else ""
        print(f"{r.id:<5} {r.numero:<20} {r.estado:<15} {fecha:<12} {usuario:<30}")

    print("\n" + "=" * 80)
