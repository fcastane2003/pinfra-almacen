#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect(
    r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"
)
cursor = conn.cursor()

print("=== DETALLES ACTUALES DE REQUISICIÓN 50 ===\n")

cursor.execute(
    """
    SELECT 
        rd.id,
        rd.producto_id,
        p.sku,
        p.nombre,
        rd.cantidad,
        p.descripcion
    FROM requisiciones_detalle rd
    JOIN productos p ON rd.producto_id = p.id
    WHERE rd.requisicion_id = 50
    ORDER BY rd.id
"""
)

detalles = cursor.fetchall()
print(f"Total detalles en BD: {len(detalles)}\n")

for i, (id_detalle, prod_id, sku, nombre, cantidad, descripcion) in enumerate(
    detalles, 1
):
    print(f"{i}. ID Detalle: {id_detalle}")
    print(f"   Producto: {sku} - {nombre}")
    print(f"   Cantidad: {cantidad}")
    print(f"   Descripción: {descripcion}")
    print()

# Identificar cuáles deben borrarse (los últimos 3)
if len(detalles) > 3:
    print("=== DETALLES QUE DEBEN BORRARSE (últimos 3) ===\n")
    for detalle in detalles[3:]:
        id_detalle, prod_id, sku, nombre, cantidad, descripcion = detalle
        print(f"ID Detalle a borrar: {id_detalle} - {sku} - {nombre}")

conn.close()
