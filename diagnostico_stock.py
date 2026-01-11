"""
Script para diagnosticar por qué el stock muestra 40 en todos los productos
"""

import sqlite3

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

# Verificar producto 3
print("=== PRODUCTO 3 (Según BD: 2 lotes, 40 unidades) ===")
cursor.execute(
    "SELECT id, numero_lote, cantidad_inicial, cantidad_disponible FROM trazabilidad_lotes_fifo WHERE producto_id=3"
)
for row in cursor.fetchall():
    print(f"  Lote {row[0]}: {row[1]} - Inicial: {row[2]}, Disponible: {row[3]}")

# Verificar producto 8
print("\n=== PRODUCTO 8 (Según BD: 3 lotes, 2000 unidades) ===")
cursor.execute(
    "SELECT id, numero_lote, cantidad_inicial, cantidad_disponible FROM trazabilidad_lotes_fifo WHERE producto_id=8"
)
for row in cursor.fetchall():
    print(f"  Lote {row[0]}: {row[1]} - Inicial: {row[2]}, Disponible: {row[3]}")

# Verificar si hay salidas registradas que afecten a estos productos
print("\n=== SALIDAS PARA PRODUCTO 3 ===")
cursor.execute(
    """SELECT d.id, d.cantidad_asignada, d.fecha_asignacion 
                 FROM distribucion_salidas_lote d
                 JOIN trazabilidad_lotes_fifo l ON d.lote_id = l.id
                 WHERE l.producto_id = 3"""
)
salidas = cursor.fetchall()
if salidas:
    total_salidas = sum(row[1] for row in salidas)
    print(f"  Total salidas: {total_salidas} unidades")
    for row in salidas:
        print(f"    - Distribucion {row[0]}: {row[1]} unidades, Fecha: {row[2]}")
else:
    print("  No hay salidas")

# Ahora calcular stock real
print("\n=== CÁLCULO DE STOCK ===")
for prod_id in [3, 8]:
    cursor.execute(
        "SELECT SUM(cantidad_inicial) FROM trazabilidad_lotes_fifo WHERE producto_id=?",
        (prod_id,),
    )
    total_entrada = cursor.fetchone()[0] or 0

    cursor.execute(
        """SELECT SUM(d.cantidad_asignada) 
                     FROM distribucion_salidas_lote d
                     JOIN trazabilidad_lotes_fifo l ON d.lote_id = l.id
                     WHERE l.producto_id = ?""",
        (prod_id,),
    )
    total_salida = cursor.fetchone()[0] or 0

    stock_real = total_entrada - total_salida
    print(
        f"Producto {prod_id}: Entrada={total_entrada} - Salida={total_salida} = Stock={stock_real}"
    )

conn.close()
