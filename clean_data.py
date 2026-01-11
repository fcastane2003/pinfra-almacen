#!/usr/bin/env python
"""Limpiar datos residuales de BD"""
from app import app, db
from sqlalchemy import text

with app.app_context():
    print("[-] Limpiando datos residuales...")

    db.session.execute(text("DELETE FROM distribucion_salidas_lote"))
    db.session.execute(text("DELETE FROM entregas"))
    db.session.execute(text("DELETE FROM facturas_detalle"))
    db.session.execute(text("DELETE FROM facturas"))
    db.session.execute(text("DELETE FROM ordenes_compra_detalle"))
    db.session.execute(text("DELETE FROM ordenes_compra"))
    db.session.execute(text("DELETE FROM movimiento_inventario"))
    db.session.execute(text("DELETE FROM trazabilidad_lotes_fifo"))
    db.session.execute(text("DELETE FROM lotes"))
    db.session.execute(text("DELETE FROM requisiciones_detalle"))
    db.session.execute(text("DELETE FROM requisiciones_estados"))
    db.session.execute(text("DELETE FROM requisiciones"))

    db.session.commit()
    print("[OK] Datos residuales limpiados exitosamente")
