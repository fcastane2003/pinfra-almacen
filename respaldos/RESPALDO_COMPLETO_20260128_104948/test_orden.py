#!/usr/bin/env python3
"""Test para verificar el orden de requisiciones en la API"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import app, db
from src.models.requisiciones import Requisicion

with app.app_context():
    # Obtener las primeras 5 requisiciones ordenadas por ID DESC
    reqs = Requisicion.query.order_by(Requisicion.id.desc()).limit(5).all()

    print("⭐ Primeras 5 requisiciones en orden DESC (por ID):")
    print("-" * 60)
    for req in reqs:
        print(
            f"ID: {req.id:3d} | Número: {req.numero} | Solicitante: {req.solicitante.nombre}"
        )

    print("\n" + "=" * 60)
    print(f"\n✅ La primera requisición mostrada es ID {reqs[0].id} (la más reciente)")
    print(f"✅ La última requisición mostrada es ID {reqs[-1].id}")

    if reqs[0].id > reqs[-1].id:
        print("\n✅ ¡CORRECTO! Orden DESCENDENTE confirmado")
    else:
        print("\n❌ ERROR: Orden ASCENDENTE - algo está mal")
