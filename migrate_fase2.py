#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de migración para agregar columnas encriptadas
FASE 2: Seguridad Avanzada
"""

from app import create_app
from src.models import db
from sqlalchemy import text

print("=" * 60)
print("🔄 MIGRACIÓN DE BASE DE DATOS - FASE 2")
print("=" * 60)

app = create_app()

with app.app_context():
    try:
        print("\n1. Agregando columnas encriptadas a tabla usuarios...")
        db.session.execute(text("ALTER TABLE usuarios ADD COLUMN email_encrypted TEXT"))
        print("   ✓ Columna email_encrypted agregada")

        db.session.execute(
            text("ALTER TABLE usuarios ADD COLUMN telefono_encrypted TEXT")
        )
        print("   ✓ Columna telefono_encrypted agregada")

        db.session.commit()
        print("\n✅ MIGRACIÓN COMPLETADA")

    except Exception as e:
        print(f"\n⚠️  Error (probablemente columnas ya existen): {e}")
        db.session.rollback()

print("\n" + "=" * 60)
print("🎯 Próximos pasos:")
print("   1. Ejecutar nuevamente: python test_fase2_initialization.py")
print("   2. Verificar que todos los tests pasen")
print("=" * 60)
