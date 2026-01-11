#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Encontrar usuario para los movimientos"""

from app import create_app
from src.models.compras import Factura
from src.models.usuarios import Usuario

app = create_app()

with app.app_context():
    # Obtener FAC-INICIAL
    fac_inicial = Factura.query.filter_by(numero_factura="FAC-INICIAL").first()

    if fac_inicial:
        print(
            f"FAC-INICIAL creada por: {fac_inicial.creado_por if hasattr(fac_inicial, 'creado_por') else 'N/A'}"
        )
        print(
            f"Usuario ID: {fac_inicial.recibido_por_id if hasattr(fac_inicial, 'recibido_por_id') else 'N/A'}"
        )
        print(f"Atributos: {dir(fac_inicial)}")

    # Obtener primer usuario (para usar como default)
    usuario = Usuario.query.first()
    if usuario:
        print(f"\nPrimer usuario en sistema:")
        print(f"  ID: {usuario.id}")
        print(f"  Email: {usuario.email if hasattr(usuario, 'email') else 'N/A'}")
        print(f"  Nombre: {usuario.nombre if hasattr(usuario, 'nombre') else 'N/A'}")
