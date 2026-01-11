#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Solución rápida: Excluir columnas encriptadas del query
Usar lazy loading approach
"""

from app import app, db
from src.models.compras import Proveedor
import sqlalchemy as sa

with app.app_context():
    # Opción 1: Actualizar las columnas encriptadas para no cargarlas por defecto
    # Usar deferred loading

    # Crear un mapeo que excluya las columnas encriptadas
    from sqlalchemy.orm import defer, undefer

    print("Probando query con defer...")

    # Query sin intentar seleccionar columnas encriptadas
    try:
        query = db.session.query(Proveedor).options(
            defer(Proveedor._contacto_encrypted),
            defer(Proveedor._email_encrypted),
            defer(Proveedor._telefono_encrypted),
        )

        proveedores = query.filter_by(activo=True).all()

        print(f"✅ Query exitoso: {len(proveedores)} proveedores encontrados")
        for p in proveedores:
            print(f"  - {p.codigo}: {p.nombre} ({p.email})")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback

        traceback.print_exc()
