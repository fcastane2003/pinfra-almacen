#!/usr/bin/env python
"""Crear tablas faltantes en la BD sin borrar datos"""
from app import app, db

with app.app_context():
    print("[*] Creando tablas faltantes...")

    # Crear SOLO las tablas que no existen
    db.create_all()

    print("[OK] Todas las tablas creadas correctamente")
