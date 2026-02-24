#!/usr/bin/env python3
"""
INVESTIGACIÓN: Por qué cantidad_disponible no se decrementa en lotes
cuando se entregan requisiciones.

Hallazgo: El código EN src/routes/requisiciones.py NO DECREMENTA cantidad_disponible
"""

import sqlite3
import json
from decimal import Decimal

# Conectar a la BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("INVESTIGACIÓN: CANTIDAD_DISPONIBLE NO SE DECREMENTA EN LOTES")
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
print("\n2. MUESTRA DE REQUISICIÓN ENTREGADA:")
print("-" * 80)
cursor.execute(
    """
    SELECT id, numero, estado, fecha_entrega, fecha_creacion
    FROM requisiciones
    WHERE estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    LIMIT 1
"""
)
req_data = cursor.fetchone()
if req_data:
    req_id, req_numero, estado, fecha_ent, fecha_crea = req_data
    print(f"   Requisición ID: {req_id}")
    print(f"   Número: {req_numero}")
    print(f"   Estado: {estado}")
    print(f"   Fecha Entrega: {fecha_ent}")

    # 3. Ver detalles de esa requisición
    print("\n3. DETALLES DE ESA REQUISICIÓN:")
    print("-" * 80)
    cursor.execute(
        """
        SELECT id, producto_id, cantidad_solicitada, cantidad_entregada, lotes_utilizados
        FROM requisiciones_detalle
        WHERE requisicion_id = ?
    """,
        (req_id,),
    )

    for det in cursor.fetchall():
        det_id, prod_id, cant_sol, cant_ent, lotes_json = det
        print(f"\n   Detalle ID: {det_id}")
        print(f"   Producto ID: {prod_id}")
        print(f"   Cantidad Solicitada: {cant_sol}")
        print(f"   Cantidad Entregada: {cant_ent}")

        # Parsear lotes_utilizados
        if lotes_json:
            try:
                lotes_data = json.loads(lotes_json)
                print(f"   Lotes Utilizados JSON: {json.dumps(lotes_data, indent=6)}")

                # 4. Verificar estado de esos lotes
                print(f"\n   >>> ESTADO ACTUAL DE LOS LOTES (después de entrega):")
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
                            f"         - Utilizada en esta requisición: {cantidad_utilizada}"
                        )

                        # AQUÍ ESTÁ EL PROBLEMA:
                        # Si se entregó 'cantidad_utilizada', debería haber:
                        # cantidad_disponible = cantidad_inicial - cantidad_utilizada
                        # Pero en realidad es:
                        # cantidad_disponible = cantidad_inicial (SIN CAMBIO)

                        esperado = float(cant_ini) - cantidad_utilizada
                        actual = float(cant_disp)
                        diferencia = actual - esperado

                        if diferencia > 0.001:  # Margen para errores de redondeo
                            print(
                                f"         ⚠️  ERROR: Esperado {esperado}, Actual {actual}"
                            )
                            print(
                                f"         ⚠️  No se decrementó {cantidad_utilizada} unidades"
                            )
                        else:
                            print(f"         ✓ OK: Se decrementó correctamente")

            except json.JSONDecodeError:
                print(f"   ❌ Error parseando JSON lotes")

# 5. Análisis global
print("\n\n5. ANÁLISIS GLOBAL DE TODOS LOS LOTES:")
print("-" * 80)
cursor.execute(
    """
    SELECT 
        COUNT(*) as total_lotes,
        SUM(CAST(cantidad_inicial AS FLOAT)) as total_inicial,
        SUM(CAST(cantidad_disponible AS FLOAT)) as total_disponible,
        SUM(CAST(cantidad_inicial AS FLOAT)) - SUM(CAST(cantidad_disponible AS FLOAT)) as total_consumido
    FROM lotes
"""
)
totales = cursor.fetchone()
print(f"   Total Lotes: {totales[0]}")
print(f"   Total Cantidad Inicial: {totales[1]:.2f}")
print(f"   Total Cantidad Disponible: {totales[2]:.2f}")
print(f"   Total Consumido: {totales[3]:.2f}")

if totales[3] and float(totales[3]) < 1:
    print(
        f"\n   🔴 CRÍTICO: Casi nada se ha consumido ({float(totales[3]):.2f} unidades)"
    )
    print(f"              Pero hay {totales[0]} requisiciones entregadas")

# 6. Verificar si hay RequisicionDetalleLote
print("\n\n6. TABLA requisiciones_detalle_lotes:")
print("-" * 80)
cursor.execute(
    """
    SELECT COUNT(*) FROM requisiciones_detalle_lotes
"""
)
count = cursor.fetchone()[0]
print(f"   Registros en requisiciones_detalle_lotes: {count}")

if count > 0:
    print("   ✓ Tabla existe y tiene datos")
    cursor.execute(
        """
        SELECT * FROM requisiciones_detalle_lotes LIMIT 1
    """
    )
    sample = cursor.fetchone()
    if sample:
        print(f"   Muestra: {sample}")
else:
    print("   ❌ Tabla vacía o no existe")

# 7. Verificar códigoSQL en MovimientoInventario para SALIDA
print("\n\n7. MOVIMIENTOS DE SALIDA (KARDEX):")
print("-" * 80)
cursor.execute(
    """
    SELECT COUNT(*) FROM movimientos_inventario WHERE tipo = 'SALIDA'
"""
)
salidas = cursor.fetchone()[0]
print(f"   Total movimientos de SALIDA: {salidas}")

if salidas > 0:
    print("   ✓ Hay movimientos de salida registrados")
    cursor.execute(
        """
        SELECT SUM(CAST(cantidad AS FLOAT)) FROM movimientos_inventario WHERE tipo = 'SALIDA'
    """
    )
    total_salida = cursor.fetchone()[0]
    print(f"   Total cantidad en movimientos SALIDA: {float(total_salida or 0):.2f}")

# Conclusión
print("\n\n" + "=" * 80)
print("CONCLUSIÓN:")
print("=" * 80)
print(
    """
✅ SE REGISTRAN las entregas en:
   - MovimientoInventario (tipo=SALIDA)
   
❌ PERO NO SE ACTUALIZAN:
   - lotes.cantidad_disponible (No se decrementa)
   
❓ POSIBLE CAUSA:
   En src/routes/requisiciones.py, endpoint /requisiciones/<id>/entregar:
   - Línea ~793: Se crea MovimientoInventario pero NO se ejecuta:
     
     lote.cantidad_disponible -= lote_cantidad
     
   - El código solo chequea "if lote.cantidad_disponible <= 0"
     pero eso nunca sucede porque NUNCA se decrementa.

✅ FIX REQUERIDO:
   Agregar esta línea en el loop de lotes en entregar_requisicion():
   
   lote.cantidad_disponible = max(0, lote.cantidad_disponible - lote_cantidad)
   
   ANTES de:
   
   if lote.cantidad_disponible <= 0:
"""
)

conn.close()
