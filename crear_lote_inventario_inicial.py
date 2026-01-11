#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app, db
from src.models import Producto, TrazabilidadLotesFifo, OrdenCompra, Proveedor
from datetime import datetime

app.app_context().push()

print("\n=== CREAR LOTE FIFO PARA INVENTARIO INICIAL ===\n")

PRODUCTO_ID = 65
CANTIDAD_INICIAL = 30

# Obtener producto
producto = db.session.query(Producto).filter_by(id=PRODUCTO_ID).first()
if not producto:
    print("ERROR: Producto no encontrado")
    exit(1)

print(f"Producto: {producto.sku} - {producto.nombre}")
print(f"Cantidad a asignar: {CANTIDAD_INICIAL:.2f}")

# Obtener proveedor (usaremos el del primer lote existente o uno por defecto)
primer_lote = (
    db.session.query(TrazabilidadLotesFifo).filter_by(producto_id=PRODUCTO_ID).first()
)

if primer_lote:
    proveedor_id = primer_lote.proveedor_id
    print(f"Usando Proveedor ID: {proveedor_id}")
else:
    print("ERROR: No hay lotes existentes para obtener proveedor")
    exit(1)

# Crear una orden de compra virtual para inventario inicial
# Buscar si ya existe una OC de inventario inicial
oc_inicial = (
    db.session.query(OrdenCompra).filter(OrdenCompra.numero.ilike("%INICIAL%")).first()
)

if not oc_inicial:
    print("\nCreando Orden de Compra para Inventario Inicial...")
    oc_inicial = OrdenCompra(
        numero="OC-INICIAL",
        proveedor_id=proveedor_id,
        fecha_creacion=producto.creado_en.date(),
        fecha_estimada_entrega=producto.creado_en.date(),
        fecha_entrega_real=producto.creado_en.date(),
        estado="Completada",
        total=0,
        observaciones="Inventario inicial del sistema",
    )
    db.session.add(oc_inicial)
    db.session.flush()
    print(f"Orden de Compra creada: ID={oc_inicial.id}, Numero={oc_inicial.numero}")
else:
    print(f"Usando Orden de Compra existente: {oc_inicial.numero}")

# Crear el lote FIFO
fecha_producto = producto.creado_en
numero_lote = f"OC-INICIAL-{PRODUCTO_ID}"

print(f"\nCreando Lote FIFO...")
print(f"  Numero Lote: {numero_lote}")
print(f"  Fecha Entrada: {fecha_producto}")
print(f"  Cantidad Inicial: {CANTIDAD_INICIAL:.2f}")

nuevo_lote = TrazabilidadLotesFifo(
    producto_id=PRODUCTO_ID,
    orden_compra_id=oc_inicial.id,
    numero_lote=numero_lote,
    cantidad_inicial=CANTIDAD_INICIAL,
    cantidad_distribuida=0,
    cantidad_disponible=CANTIDAD_INICIAL,
    fecha_entrada=fecha_producto,
    proveedor_id=proveedor_id,
    estado="Disponible",
)

db.session.add(nuevo_lote)
db.session.commit()

print(f"\n[SUCCESS] Lote FIFO creado exitosamente")
print(f"  ID: {nuevo_lote.id}")
print(f"  Numero: {nuevo_lote.numero_lote}")
print(f"  Cantidad Disponible: {nuevo_lote.cantidad_disponible:.2f}")

# Verificar que la ecuacion es correcta
lotes = db.session.query(TrazabilidadLotesFifo).filter_by(producto_id=PRODUCTO_ID).all()
total_inicial = sum(l.cantidad_inicial for l in lotes)
total_distribuida = sum(l.cantidad_distribuida for l in lotes)

print(f"\n=== VERIFICACION ===")
print(f"Total Inicial (lotes): {total_inicial:.2f}")
print(f"Total Distribuida: {total_distribuida:.2f}")
print(f"Stock disponible esperado: {total_inicial - total_distribuida:.2f}")
print(f"Stock actual en producto: {producto.stock_actual:.2f}")

if producto.stock_actual == (total_inicial - total_distribuida):
    print("\n[CORRECTO] El sistema esta balanceado!")
else:
    diferencia = producto.stock_actual - (total_inicial - total_distribuida)
    print(f"\n[ERROR] Aun hay diferencia de: {diferencia:.2f}")

print("\n" + "=" * 60)
