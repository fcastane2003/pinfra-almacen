#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ANÁLISIS: ¿De dónde vienen los detalles de 52-71?

Mapeo en Excel:
- 52 -> 53: Los detalles en ID 52 deberían ir a ID 53
- 53 -> 54: Los detalles en ID 53 deberían ir a ID 54
- ...

PERO el estado actual es:
- IDs 1-51: Tienen detalles (no se han movido)
- IDs 52-71: Vacíos (nunca recibieron detalles)
- IDs 72-129: Algunos tienen detalles

Conclusión: El mapeo está INCOMPLETO.

Debo asumir que el patrón es una ROTACIÓN CIRCULAR:
- Detalles de IDs 1-51 van a IDs 52-102 (distribuyéndose de a pares/múltiplos)
- Detalles de IDs 52-102 van a donde corresponda
- Detalles de IDs 103-129 van a donde corresponda

Pero eso es especulación. Mejor estrategia:
Mostrar el ESTADO ACTUAL y pregunta al usuario qué debería ser distribuido.
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("\n=== ANÁLISIS DEL PROBLEMA ===\n")

print("ESTADO ACTUAL DE DETALLES:")
cursor.execute(
    """
    SELECT requisicion_id, COUNT(*) as cantidad
    FROM requisiciones_detalle
    GROUP BY requisicion_id
    ORDER BY requisicion_id
"""
)

datos = cursor.fetchall()
total = 0
for req_id, cantidad in datos:
    total += cantidad
    print(f"  ID {req_id:3d}: {cantidad:3d} detalles")

print(f"\nTOTAL: {total} detalles en {len(datos)} requisiciones con datos")
print(f"VACÍAS: {129 - len(datos)} requisiciones sin detalles")

# Estadísticas
cantidades = [cantidad for _, cantidad in datos]
print(f"\nESTADÍSTICAS:")
print(f"  Máximo: {max(cantidades)}")
print(f"  Mínimo: {min(cantidades)}")
print(f"  Promedio: {sum(cantidades) / len(cantidades):.1f}")

# El problema es evidente:
print("\n¿CUÁL ES EL PROBLEMA?")
print("Los detalles están en IDs 1-51 y algunos en 72-129")
print("Pero IDs 52-71 y otros están COMPLETAMENTE VACÍOS")
print("\nEsto significa que el mapeo en CORRECCIONES_IDS.xlsx NO es completo.")
print("No especifica de dónde vienen los detalles para IDs 52-71")

print("\nSOLUCIÓN POSIBLE:")
print("El mapeo debería ROTAR los detalles:")
print("  1. Detalles de ID 1 -> ID 52")
print("  2. Detalles de ID 2 -> ID 53")
print("  ...")
print("  51. Detalles de ID 51 -> ID 102")

print("\nPero como IDs solo van hasta 129, habría que ser creativo...")
print("Opción: Usar un mapeo CÍCLICO donde los detalles se redistribuyen")
print("de forma equitativa entre las 129 requisiciones")

cursor.close()
conn.close()
