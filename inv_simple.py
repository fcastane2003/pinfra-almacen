#!/usr/bin/env python3
"""
INVESTIGACIÓN: Por qué cantidad_disponible no se decrementa en lotes
cuando se entregan requisiciones.
"""

import sqlite3
import json
from decimal import Decimal

# Conectar a la BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("INVESTIGACION: CANTIDAD_DISPONIBLE NO SE DECREMENTA EN LOTES")
print("=" * 80)

# 1. Verificar que hay requisiciones entregadas
print("\n1. REQUISICIONES ENTREGADAS EN EL SISTEMA:")
print("-" * 80)
cursor.execute(
    """
    SELECT COUNT(*) as total, estado 
    FROM requisiciones 
    GROUP BY estado
"""
)
for row in cursor.fetchall():
    print(f"   {row[1]}: {row[0]} requisiciones")

# 2. Inspeccionar una requisición entregada
print("\n2. MUESTRA DE REQUISICION ENTREGADA:")
print("-" * 80)
cursor.execute(
    """
    SELECT id, numero, estado 
    FROM requisiciones
    WHERE estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    LIMIT 1
"""
)
req_data = cursor.fetchone()
if req_data:
    req_id, req_numero, estado = req_data
    print(f"   Requisicion ID: {req_id}")
    print(f"   Numero: {req_numero}")
    print(f"   Estado: {estado}")

    # 3. Ver detalles de esa requisición
    print("\n3. DETALLES DE ESA REQUISICION:")
    print("-" * 80)
    cursor.execute(
        """
        SELECT id, producto_id, cantidad_solicitada, cantidad_entregada, lotes_utilizados
        FROM requisiciones_detalle
        WHERE requisicion_id = ?
    """,
        (req_id,),
    )

    detalles = cursor.fetchall()
    if not detalles:
        print("   Sin detalles encontrados")
    else:
        for i, det in enumerate(detalles, 1):
            det_id, prod_id, cant_sol, cant_ent, lotes_json = det
            print(f"\n   Detalle #{i}:")
            print(f"   - Producto ID: {prod_id}")
            print(f"   - Cantidad Solicitada: {cant_sol}")
            print(f"   - Cantidad Entregada: {cant_ent}")

            # Parsear lotes_utilizados
            if lotes_json:
                try:
                    lotes_data = json.loads(lotes_json)
                    print(f"   - Lotes Utilizados: {len(lotes_data)} lotes")

                    # 4. Verificar estado de esos lotes
                    print(f"\n   >>> ESTADO ACTUAL DE LOS LOTES (despues de entrega):")
                    for lote_info in lotes_data:
                        lote_id = lote_info.get("lote_id")
                        cantidad_utilizada = float(lote_info.get("cantidad", 0))

                        cursor.execute(
                            """
                            SELECT id, cantidad_inicial, cantidad_disponible, codigo_lote
                            FROM lotes
                            WHERE id = ?
                        """,
                            (lote_id,),
                        )
                        lote_actual = cursor.fetchone()

                        if lote_actual:
                            lid, cant_ini, cant_disp, codigo = lote_actual
                            print(f"\n       Lote {codigo} (ID: {lid}):")
                            print(f"         - Cantidad Inicial: {cant_ini}")
                            print(f"         - Cantidad Disponible: {cant_disp}")
                            print(
                                f"         - Utilizada en esta requisicion: {cantidad_utilizada}"
                            )

                            esperado = float(cant_ini) - cantidad_utilizada
                            actual = float(cant_disp)
                            diferencia = actual - esperado

                            if diferencia > 0.001:
                                print(
                                    f"         ERROR: Esperado {esperado}, Actual {actual}"
                                )
                                print(
                                    f"         NO SE DECREMENTO {cantidad_utilizada} unidades"
                                )
                            else:
                                print(f"         OK: Se decremento correctamente")

                except json.JSONDecodeError:
                    print(f"   ERROR parseando JSON lotes")
else:
    print("   No hay requisiciones entregadas")

# 5. Análisis global
print("\n\n5. ANALISIS GLOBAL DE TODOS LOS LOTES:")
print("-" * 80)
cursor.execute(
    """
    SELECT 
        COUNT(*) as total_lotes,
        SUM(CAST(cantidad_inicial AS FLOAT)) as total_inicial,
        SUM(CAST(cantidad_disponible AS FLOAT)) as total_disponible
    FROM lotes
"""
)
totales = cursor.fetchone()
print(f"   Total Lotes: {totales[0]}")
print(f"   Total Cantidad Inicial: {totales[1]:.2f}")
print(f"   Total Cantidad Disponible: {totales[2]:.2f}")

total_consumido = float(totales[1] or 0) - float(totales[2] or 0)
print(f"   Total Consumido (calculado): {total_consumido:.2f}")

if total_consumido < 1:
    print(f"\n   CRITICO: Casi nada se consumio ({total_consumido:.2f} unidades)")
    print(f"            Pero hay requisiciones entregadas")

# 6. Contar movimientos de salida
print("\n\n6. MOVIMIENTOS DE SALIDA (KARDEX):")
print("-" * 80)
cursor.execute(
    """
    SELECT COUNT(*) FROM movimientos_inventario WHERE tipo = 'SALIDA'
"""
)
salidas = cursor.fetchone()[0]
print(f"   Total movimientos de SALIDA: {salidas}")

if salidas > 0:
    cursor.execute(
        """
        SELECT SUM(CAST(cantidad AS FLOAT)) FROM movimientos_inventario WHERE tipo = 'SALIDA'
    """
    )
    total_salida = cursor.fetchone()[0]
    print(f"   Total cantidad en movimientos SALIDA: {float(total_salida or 0):.2f}")

# Conclusión
print("\n\n" + "=" * 80)
print("CONCLUSION:")
print("=" * 80)
print(
    """
PROBLEMA IDENTIFICADO:

Los lotes NO se decrementan cuando se entregan requisiciones.

El codigo en src/routes/requisiciones.py:
- SI registra MovimientoInventario (tipo=SALIDA)
- PERO NO actualiza lote.cantidad_disponible

LINEA FALTANTE en entregar_requisicion() alrededor de linea 793:

    lote.cantidad_disponible -= lote_cantidad
    
NECESITA SER AGREGADA ANTES DE:
    
    if lote.cantidad_disponible <= 0:
"""
)

conn.close()
