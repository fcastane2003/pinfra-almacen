#!/usr/bin/env python
# -*- coding: utf-8 -*-

import json
from app import app, db
from src.models import Producto, TrazabilidadLotesFifo, OrdenCompra
from datetime import datetime

app.app_context().push()

print("\n" + "=" * 100)
print("CREAR LOTES FIFO PARA INVENTARIOS INICIALES - TODOS LOS PRODUCTOS")
print("=" * 100)

# Cargar discrepancias
try:
    with open("discrepancias_productos.json", "r", encoding="utf-8") as f:
        productos_con_discrepancia = json.load(f)
except FileNotFoundError:
    print("ERROR: No se encontro archivo discrepancias_productos.json")
    exit(1)

# Obtener u crear OC-INICIAL (reutilizar si existe)
oc_inicial = (
    db.session.query(OrdenCompra).filter(OrdenCompra.numero == "OC-INICIAL").first()
)

if not oc_inicial:
    print(
        "\nCreando Orden de Compra OC-INICIAL (contenedor de inventarios iniciales)..."
    )
    # Usar proveedor 3 (el mas comun en los datos)
    oc_inicial = OrdenCompra(
        numero="OC-INICIAL",
        proveedor_id=3,
        fecha_creacion=datetime(2025, 12, 23).date(),
        fecha_estimada_entrega=datetime(2025, 12, 23).date(),
        fecha_entrega_real=datetime(2025, 12, 23).date(),
        estado="Completada",
        total=0,
        observaciones="Contenedor para inventarios iniciales del sistema",
    )
    db.session.add(oc_inicial)
    db.session.flush()
    print(f"  [OK] OC-INICIAL creada con ID={oc_inicial.id}")
else:
    print(f"\nUsando OC-INICIAL existente (ID={oc_inicial.id})")

# Procesar productos con discrepancia
print(f"\n[PROCESANDO {len(productos_con_discrepancia)} PRODUCTOS CON DISCREPANCIA]")

lotes_creados = 0
lotes_error = 0

for i, prod_data in enumerate(productos_con_discrepancia, 1):
    producto_id = prod_data["id"]
    diferencia = abs(prod_data["diferencia"])  # Tomar valor absoluto

    try:
        producto = db.session.query(Producto).get(producto_id)
        if not producto:
            print(f"  [{i}] ERROR: Producto ID {producto_id} no encontrado")
            lotes_error += 1
            continue

        # Crear lote FIFO
        numero_lote = f"OC-INICIAL-{producto_id}"

        nuevo_lote = TrazabilidadLotesFifo(
            producto_id=producto_id,
            orden_compra_id=oc_inicial.id,
            numero_lote=numero_lote,
            cantidad_inicial=diferencia,
            cantidad_distribuida=0,
            cantidad_disponible=diferencia,
            fecha_entrada=(
                producto.creado_en.date()
                if hasattr(producto.creado_en, "date")
                else producto.creado_en
            ),
            proveedor_id=3,
            estado="Disponible",
        )

        db.session.add(nuevo_lote)
        db.session.flush()

        lotes_creados += 1
        print(f"  [{i}] OK: {producto.sku} | {diferencia:.0f} unidades | {numero_lote}")

    except Exception as e:
        lotes_error += 1
        print(f"  [{i}] ERROR Producto ID {producto_id}: {str(e)[:80]}")

# Hacer commit
try:
    db.session.commit()
    print(f"\n[RESULTADO]")
    print(f"  Lotes creados: {lotes_creados}")
    print(f"  Errores: {lotes_error}")
    print(f"  Total procesados: {lotes_creados + lotes_error}")
except Exception as e:
    db.session.rollback()
    print(f"\nERROR al hacer commit: {str(e)}")
    exit(1)

print("\n" + "=" * 100)
print("PROCESO COMPLETADO")
print("=" * 100 + "\n")
