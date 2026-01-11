#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script simple para eliminar requisiciones de prueba sin cargar relaciones
"""
import sys
import os
from sqlalchemy import text

sys.path.insert(0, ".")

from app import app, db

print("\n" + "=" * 70)
print("ELIMINACION DE REQUISICIONES DE PRUEBA (79 y 80)")
print("=" * 70)

with app.app_context():
    try:
        # Verificar que existen
        print("\n[ANTES DE ELIMINAR]")

        req_79 = db.session.execute(
            text("SELECT id, numero FROM requisiciones WHERE id = 79")
        ).fetchone()
        req_80 = db.session.execute(
            text("SELECT id, numero FROM requisiciones WHERE id = 80")
        ).fetchone()

        print(f"  Requisicion 79: {req_79[1] if req_79 else 'NO ENCONTRADA'}")
        print(f"  Requisicion 80: {req_80[1] if req_80 else 'NO ENCONTRADA'}")

        # Eliminar requisiciones de forma directa
        eliminar_count = 0

        if req_79:
            # Eliminar referencias primero
            db.session.execute(
                text("DELETE FROM requisiciones_detalle WHERE requisicion_id = 79")
            )
            db.session.execute(
                text("DELETE FROM requisiciones_estados WHERE requisicion_id = 79")
            )
            # Eliminar la requisicion
            db.session.execute(text("DELETE FROM requisiciones WHERE id = 79"))
            eliminar_count += 1
            print(f"\n  [OK] Requisicion 79 ({req_79[1]}) eliminada")

        if req_80:
            # Eliminar referencias primero
            db.session.execute(
                text("DELETE FROM requisiciones_detalle WHERE requisicion_id = 80")
            )
            db.session.execute(
                text("DELETE FROM requisiciones_estados WHERE requisicion_id = 80")
            )
            # Eliminar la requisicion
            db.session.execute(text("DELETE FROM requisiciones WHERE id = 80"))
            eliminar_count += 1
            print(f"  [OK] Requisicion 80 ({req_80[1]}) eliminada")

        # Commit
        db.session.commit()

        print(f"\n[RESULTADO]")
        print(f"  [OK] {eliminar_count} requisiciones eliminadas exitosamente")

        # Verificar después
        print(f"\n[DESPUES DE ELIMINAR]")
        req_79_check = db.session.execute(
            text("SELECT id FROM requisiciones WHERE id = 79")
        ).fetchone()
        req_80_check = db.session.execute(
            text("SELECT id FROM requisiciones WHERE id = 80")
        ).fetchone()

        print(f"  Requisicion 79: {'ELIMINADA' if not req_79_check else 'AUN EXISTE'}")
        print(f"  Requisicion 80: {'ELIMINADA' if not req_80_check else 'AUN EXISTE'}")

        # Contar totales
        total_reqs = db.session.execute(
            text("SELECT COUNT(*) FROM requisiciones")
        ).scalar()

        reqs_2026 = db.session.execute(
            text(
                "SELECT COUNT(*) FROM requisiciones WHERE numero LIKE 'REQ-__01%' OR numero LIKE 'REQ-070126%'"
            )
        ).scalar()

        print(f"\n[CONTEO FINAL]")
        print(f"  Total requisiciones: {total_reqs}")
        print(f"  Requisiciones en 2026: {reqs_2026}")

        # Mostrar última del 2025
        req_ultima = db.session.execute(
            text(
                "SELECT id, numero, estado, fecha_solicitud FROM requisiciones WHERE numero LIKE '%2025%' ORDER BY id DESC LIMIT 1"
            )
        ).fetchone()

        if req_ultima:
            print(f"\n[ULTIMA REQUISICION 2025]")
            print(f"  ID: {req_ultima[0]}")
            print(f"  Numero: {req_ultima[1]}")
            print(f"  Estado: {req_ultima[2]}")
            print(f"  Fecha: {req_ultima[3]}")

        print("\n" + "=" * 70)
        print("[OK] LIMPIEZA COMPLETADA - LISTO PARA PRIMER REQUISICION 2026")
        print("=" * 70 + "\n")

    except Exception as e:
        db.session.rollback()
        print(f"\n[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        print("\n" + "=" * 70 + "\n")
        sys.exit(1)
