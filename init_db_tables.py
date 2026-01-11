#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para crear la tabla usuario_2fa
"""

from app import app, db
from src.models import Usuario2FA

with app.app_context():
    print("[*] Creando tablas faltantes...")

    # Crear todas las tablas
    db.create_all()

    print("[OK] Tabla usuario_2fa creada")
    print("[OK] Todas las tablas inicializadas correctamente")
