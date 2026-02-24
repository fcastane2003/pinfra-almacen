#!/usr/bin/env python
# -*- coding: utf-8 -*-
from app import app
from src.models import db, Requisicion, MovimientoInventario

with app.app_context():
    total_req = db.session.query(Requisicion).count()
    print(f"Total requisiciones: {total_req}")

    entradas_sin_obs = (
        db.session.query(MovimientoInventario)
        .filter(
            MovimientoInventario.tipo == "ENTRADA",
            (MovimientoInventario.observaciones == None)
            | (MovimientoInventario.observaciones == ""),
        )
        .count()
    )

    print(f"ENTRADAS con observaciones vacías: {entradas_sin_obs}")

    if entradas_sin_obs > 0:
        ejemplos = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "ENTRADA",
                (MovimientoInventario.observaciones == None)
                | (MovimientoInventario.observaciones == ""),
            )
            .limit(3)
            .all()
        )

        print(f"\nEjemplos:")
        for e in ejemplos:
            print(
                f"  ID {e.id}: PROD-{e.producto_id}, Ref={e.referencia_tipo}:{e.referencia_id}"
            )
