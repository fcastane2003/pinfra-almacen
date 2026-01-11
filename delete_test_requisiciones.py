#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para eliminar las requisiciones de prueba (79 y 80) de Patricia
Esto es para limpiar las pruebas antes de crear la primer requisición real de 2026
"""
import sys
import os

# Configurar encoding para Windows
os.environ["PYTHONIOENCODING"] = "utf-8"
sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None

sys.path.insert(0, ".")

from app import app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle

print("\n" + "=" * 70)
print("ELIMINACIÓN DE REQUISICIONES DE PRUEBA (79 y 80)")
print("=" * 70)

with app.app_context():
    try:
        # Buscar las requisiciones 79 y 80
        req_79 = Requisicion.query.filter_by(id=79).first()
        req_80 = Requisicion.query.filter_by(id=80).first()

        print("\n[ANTES DE ELIMINAR]")
        print(f"  Requisición 79: {req_79.numero if req_79 else 'NO ENCONTRADA'}")
        print(f"  Requisición 80: {req_80.numero if req_80 else 'NO ENCONTRADA'}")

        # Eliminar las requisiciones y sus detalles
        eliminar_count = 0

        if req_79:
            # Eliminar primero los detalles
            RequisicionDetalle.query.filter_by(requisicion_id=79).delete()
            db.session.delete(req_79)
            eliminar_count += 1
            print(f"  [OK] Requisicion 79 ({req_79.numero}) eliminada")

        if req_80:
            # Eliminar primero los detalles
            RequisicionDetalle.query.filter_by(requisicion_id=80).delete()
            db.session.delete(req_80)
            eliminar_count += 1
            print(f"  [OK] Requisicion 80 ({req_80.numero}) eliminada")

        # Commit de la transacción
        db.session.commit()

        print(f"\n[RESULTADO]")
        print(f"  [OK] {eliminar_count} requisiciones eliminadas exitosamente")

        # Verificar estado después
        print(f"\n[DESPUÉS DE ELIMINAR]")
        req_79_check = Requisicion.query.filter_by(id=79).first()
        req_80_check = Requisicion.query.filter_by(id=80).first()
        print(f"  Requisición 79: {'ELIMINADA' if not req_79_check else 'AÚN EXISTE'}")
        print(f"  Requisición 80: {'ELIMINADA' if not req_80_check else 'AÚN EXISTE'}")

        # Contar requisiciones totales en 2026
        from datetime import datetime

        reqs_2026 = Requisicion.query.filter(
            Requisicion.fecha_solicitud >= datetime(2026, 1, 1),
            Requisicion.fecha_solicitud < datetime(2027, 1, 1),
        ).count()

        print(f"\n[CONTEO FINAL]")
        print(f"  Requisiciones en 2026: {reqs_2026}")
        print(
            f"  Requisiciones en 2025: {Requisicion.query.filter(Requisicion.numero.like('REQ-%-2025')).count() if any('2025' in r.numero for r in Requisicion.query.all()) else 'Calculando...'}"
        )

        # Mostrar la última requisición del 2025
        from sqlalchemy import desc

        req_2025_ultima = (
            Requisicion.query.filter(Requisicion.numero.like("%2025%"))
            .order_by(desc(Requisicion.id))
            .first()
        )

        if req_2025_ultima:
            print(f"\n[ÚLTIMA REQUISICIÓN 2025]")
            print(f"  ID: {req_2025_ultima.id}")
            print(f"  Número: {req_2025_ultima.numero}")
            print(f"  Estado: {req_2025_ultima.estado}")
            print(
                f"  Fecha: {req_2025_ultima.fecha_solicitud.strftime('%d/%m/%Y %H:%M:%S')}"
            )

        print("\n" + "=" * 70)
        print("[OK] LIMPIEZA COMPLETADA - LISTO PARA PRIMER REQUISICION 2026")
        print("=" * 70 + "\n")

    except Exception as e:
        db.session.rollback()
        print(f"\n[ERROR] {str(e)}")
        print("\n" + "=" * 70 + "\n")
        sys.exit(1)
