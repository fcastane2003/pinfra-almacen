#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, ".")
from app import app, db
from sqlalchemy import text

with app.app_context():
    print("\n[REQUISICIONES EN 2026]")
    reqs_2026 = db.session.execute(
        text(
            'SELECT id, numero, solicitante_id, fecha_solicitud FROM requisiciones WHERE strftime("%Y", fecha_solicitud) = "2026" ORDER BY id DESC'
        )
    ).fetchall()

    print(f"Total: {len(reqs_2026)}")
    for req in reqs_2026:
        print(
            f"  ID={req[0]}, Numero={req[1]}, Solicitante_ID={req[2]}, Fecha={req[3]}"
        )

    print(f"\n[TOTALES]")
    total = db.session.execute(text("SELECT COUNT(*) FROM requisiciones")).scalar()
    print(f"Total requisiciones: {total}")

    print(f"\n[ULTIMAS 5 REQUISICIONES]")
    todas = db.session.execute(
        text("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 5")
    ).fetchall()

    for req in todas:
        print(f"  ID={req[0]}, Numero={req[1]}")

    print()
