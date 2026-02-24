#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Corregir número de requisición REQ-120126-001 a REQ-120126-008"""

from src.models import db
from src.models.requisiciones import Requisicion
from app import create_app

app = create_app()

with app.app_context():
    # Encontrar la requisición con el número incorrecto
    req = Requisicion.query.filter_by(numero="REQ-120126-001").first()

    if req:
        print("\n[OK] Encontrada requisicion:")
        print(f"  ID: {req.id}")
        print(f"  Numero anterior: {req.numero}")
        print(f"  Estado: {req.estado}")

        # Cambiar el número
        req.numero = "REQ-120126-008"
        db.session.commit()

        print(f"  Numero actualizado: {req.numero}")
        print("\n[OK] Cambio completado exitosamente")
    else:
        print("[ERROR] No se encontro la requisicion")
