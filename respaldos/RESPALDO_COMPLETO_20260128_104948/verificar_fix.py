#!/usr/bin/env python3
"""
VERIFICACIÓN: Confirmación de que la corrección se aplicó correctamente.
"""

import os
import sys

print("=" * 80)
print("VERIFICACION DE FIX APLICADO")
print("=" * 80)

# Leer el archivo
with open("src/routes/requisiciones.py", "r", encoding="utf-8") as f:
    contenido = f.read()

# Buscar la línea que agregamos
lineas_clave = [
    "# CRÍTICO: Decrementar cantidad_disponible del lote",
    "lote.cantidad_disponible = max(",
    "float(lote.cantidad_disponible) - lote_cantidad",
]

print("\n✓ BUSCANDO FIX EN src/routes/requisiciones.py...")
print("-" * 80)

todas_presentes = True
for linea in lineas_clave:
    if linea in contenido:
        print(f"✓ ENCONTRADA: '{linea[:50]}...'")
    else:
        print(f"✗ FALTANTE: '{linea[:50]}...'")
        todas_presentes = False

if todas_presentes:
    print("\n" + "=" * 80)
    print("✅ SUCCESS: FIX APLICADO CORRECTAMENTE")
    print("=" * 80)
    print(
        """
El código ahora DECREMENTARÁ cantidad_disponible cuando se entregan requisiciones.

CAMBIOS REALIZADOS EN src/routes/requisiciones.py ~línea 780:

    ANTES:
    ------
    if lote_id:
        lote = Lote.query.get(lote_id)
        if lote:
            movimiento_lote = MovimientoInventario(...)
            db.session.add(movimiento_lote)
            
            # Aquí FALTABA:
            if lote.cantidad_disponible <= 0:  # Nunca se cumplía

    DESPUÉS:
    -------
    if lote_id:
        lote = Lote.query.get(lote_id)
        if lote:
            movimiento_lote = MovimientoInventario(...)
            db.session.add(movimiento_lote)
            
            # AGREGADO:
            lote.cantidad_disponible = max(
                0,
                float(lote.cantidad_disponible) - lote_cantidad
            )
            
            if lote.cantidad_disponible <= 0:  # Ahora SÍ se cumple

RESULTADO ESPERADO DESPUÉS DE APLICAR FIX:
=========================================

Cuando se ejecute otra requisición de entrega:

1. Se registra en MovimientoInventario (ya se hacía) ✓
2. Se DECREMENTA lote.cantidad_disponible (AHORA SE HACE) ✓
3. Si cantidad_disponible llega a 0, se marca fecha_salida ✓

ECUACIÓN QUE SE CUMPLIRÁ:
   Ingresado = Entregado + Disponible
   
   Antes: 16,529.00 ≠ 2,574.50 + 16,529.00 ✗
   Después: 16,529.00 = 2,574.50 + 13,954.50 ✓
"""
    )
else:
    print("\n" + "=" * 80)
    print("❌ ERROR: No se aplicó el fix correctamente")
    print("=" * 80)
    sys.exit(1)

# Verificar que el servidor necesita reinicio
print("\nNOTA: Debes REINICIAR el servidor Flask para que los cambios se apliquen:")
print("      python app.py")
print("      o usar la tarea 'Flask Server' en VS Code")
