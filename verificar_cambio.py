#!/usr/bin/env python3
"""Verificar que el cambio se aplicó correctamente."""

from app import app, db
from models.requisicion import Requisicion
from sqlalchemy import func

with app.app_context():
    print("\n========== VERIFICACION DEL CAMBIO ==========\n")

    # Consultar requisiciones de 2026 ordenadas por número
    reqs_2026 = (
        db.session.query(Requisicion)
        .filter(func.year(Requisicion.fecha_solicitud) == 2026)
        .order_by(Requisicion.numero)
        .all()
    )

    print(f"Total requisiciones en 2026: {len(reqs_2026)}\n")
    print("LISTA ACTUAL:")
    for req in reqs_2026:
        estado_abrev = req.estado[0] if req.estado else "?"
        print(f"  ID {req.id}: {req.numero} - {req.estado}")

    # Verificación específica
    req_85 = db.session.query(Requisicion).filter(Requisicion.id == 85).first()
    if req_85:
        print(f"\n[VERIF] Requisición ID 85:")
        print(f"  Numero: {req_85.numero}")
        print(f"  Estado: {req_85.estado}")

        if req_85.numero == "REQ-120126-008":
            print("\n[SUCCESS] El cambio se aplicó CORRECTAMENTE!")
        else:
            print(f"\n[ERROR] Número incorrecto: {req_85.numero}")
    else:
        print("[ERROR] No se encontró requisición ID 85")
