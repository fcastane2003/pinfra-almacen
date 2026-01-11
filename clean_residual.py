#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para limpiar datos residuales de requisiciones, órdenes y facturas
"""

import sys

sys.path.insert(0, "C:\\Users\\francisco.castaneda\\almacen-pinfra")

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///instance/almacen_pinfra.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# Importar modelos
from app.models.requisicion import Requisicion, RequisicionDetalle
from app.models.ordenes import OrdenCompra, OrdenCompraDetalle
from app.models.factura import Factura, FacturaDetalle

with app.app_context():
    # Limpiar datos en orden correcto (por dependencias FK)
    print("[-] Limpiando datos residuales...")

    # Limpiar distribución de salidas de lote (FK a movimiento_inventario)
    db.session.execute("DELETE FROM distribucion_salidas_lote")
    print("[*] Distribución de salidas de lote limpiada")

    # Limpiar entregas
    db.session.execute("DELETE FROM entregas")
    print("[*] Entregas limpiadas")

    # Limpiar detalles de factura
    db.session.execute("DELETE FROM facturas_detalle")
    print("[*] Detalles de factura limpiados")

    # Limpiar facturas
    db.session.execute("DELETE FROM facturas")
    print("[*] Facturas limpiadas")

    # Limpiar detalles de orden de compra
    db.session.execute("DELETE FROM ordenes_compra_detalle")
    print("[*] Detalles de orden de compra limpiados")

    # Limpiar órdenes de compra
    db.session.execute("DELETE FROM ordenes_compra")
    print("[*] Órdenes de compra limpiadas")

    # Limpiar movimientos de inventario (FK a requisición_detalle y lotes)
    db.session.execute("DELETE FROM movimiento_inventario")
    print("[*] Movimientos de inventario limpiados")

    # Limpiar trazabilidad FIFO
    db.session.execute("DELETE FROM trazabilidad_lotes_fifo")
    print("[*] Trazabilidad FIFO limpiada")

    # Limpiar lotes
    db.session.execute("DELETE FROM lotes")
    print("[*] Lotes limpiados")

    # Limpiar detalles de requisición
    db.session.execute("DELETE FROM requisiciones_detalle")
    print("[*] Detalles de requisición limpiados")

    # Limpiar estados de requisición
    db.session.execute("DELETE FROM requisiciones_estados")
    print("[*] Estados de requisición limpiados")

    # Limpiar requisiciones
    db.session.execute("DELETE FROM requisiciones")
    print("[*] Requisiciones limpiadas")

    # Commit
    db.session.commit()
    print("\n[OK] Datos residuales limpiados exitosamente")
