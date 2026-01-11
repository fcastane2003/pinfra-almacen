#!/usr/bin/env python3
"""
Script para mostrar requisiciones por usuario de forma legible
"""
import sys

sys.path.insert(0, ".")

from app import app, db
from sqlalchemy import text

with app.app_context():
    print("\n" + "=" * 70)
    print("REQUISICIONES POR USUARIO")
    print("=" * 70)

    resultado = db.session.execute(
        text(
            """
            SELECT u.username, u.nombre, COUNT(r.id) as cant_req
            FROM usuarios u
            LEFT JOIN requisiciones r ON u.id = r.solicitante_id
            GROUP BY u.id, u.username, u.nombre
            ORDER BY cant_req DESC
        """
        )
    ).fetchall()

    print(f"\n{'Usuario':<25} {'Nombre Completo':<30} {'Requisiciones':>15}\n")
    print("-" * 70)

    total = 0
    for username, nombre, cant in resultado:
        print(f"{username:<25} {nombre:<30} {cant:>15}")
        total += cant

    print("-" * 70)
    print(f"{'TOTAL':<25} {'':<30} {total:>15}")
    print("=" * 70 + "\n")
