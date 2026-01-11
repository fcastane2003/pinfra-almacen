#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
REPORTE FINAL DE AUDITORIA DE INTEGRIDAD DE DATOS DE INVENTARIO
Validación: INVENTARIO_FINAL = INVENTARIO_INICIAL + COMPRAS_COMPLETADAS - REQUISICIONES_ENTREGADAS
"""

import json

print("\n" + "=" * 120)
print("REPORTE FINAL - AUDITORIA DE INTEGRIDAD DE DATOS DE INVENTARIO")
print("=" * 120)

with open("auditoria_inventario.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"\nFecha de Auditoria: {data['fecha_auditoria']}")
print("\n[RESUMEN EJECUTIVO]")
print(f"Total de Productos: {data['total_productos']}")
print(f"Productos Correctos: {data['productos_ok']}")
print(f"Productos con Discrepancias: {data['productos_discrepancias']}")
print(f"Porcentaje de Exactitud: {data['porcentaje_exactitud']}%")

print("\n" + "-" * 120)
print("[HALLAZGO CRITICO #1: FAC-INICIAL en Estado Incorrecto]")
print("-" * 120)
print(
    """
PROBLEMA: La factura inicial (FAC-INICIAL) que contiene el inventario base de 91 productos
estaba marcada como "Pagada" en lugar de "Completada".

IMPACTO: El script de auditoría solo busca facturas "Completada", por lo que ignoraba
FAC-INICIAL completamente, causando que el inventario_inicial fuera 0 para la mayoría de
productos.

ESTADO: REPARADO
- FAC-INICIAL cambió a estado "Completada"
- Los detalles fueron marcados como "Recibido"
- Se intentó crear movimientos de inventario (parcialmente exitoso)

RESULTADO: Después del cambio, 29 productos ahora muestran stock correcto (27.88% de exactitud).
"""
)

print("\n" + "-" * 120)
print("[HALLAZGO CRITICO #2: Movimientos de Inventario No se Crearon Correctamente]")
print("-" * 120)
print(
    """
PROBLEMA: Aunque FAC-INICIAL fue procesada, no se crearon los movimientos de inventario
para todos los productos. El flag 'procesada_inventario' sigue en False.

EJEMPLO: PROD-001 (Aceite lustrador para madera atomizador)
- Stock Actual en BD: 0 (INCORRECTO)
- Stock Esperado: 5 (CORRECTO)
- Diferencia: -5 unidades faltantes
- Tiene una compra completada de 5 unidades, pero stock_actual no fue actualizado a 5

CAUSA: El código que actualiza producto.stock_actual cuando se procesa una factura
no se ejecutó correctamente durante el re-procesamiento de FAC-INICIAL.

SOLUCION PENDIENTE: 
1. Crear y ejecutar script que vuelva a procesar FAC-INICIAL
2. Para cada detalle de FAC-INICIAL:
   - Sumar cantidad al stock_actual del producto
   - Crear movimiento de inventario de tipo "Entrada"
3. Re-ejecutar auditoría para verificación
"""
)

print("\n" + "-" * 120)
print("[PRODUCTOS CON MAYORES DISCREPANCIAS]")
print("-" * 120)

discrepancias_sorted = sorted(
    data["discrepancias"], key=lambda x: abs(x["diferencia"]), reverse=True
)

for i, disc in enumerate(discrepancias_sorted[:10], 1):
    print(f"\n{i}. {disc['codigo']} - {disc['nombre'][:60]}")
    print(f"   Stock Actual: {disc['stock_actual_bd']}")
    print(f"   Stock Esperado: {disc['stock_esperado']}")
    print(f"   Diferencia: {disc['diferencia']}")
    print(
        f"   Cálculo: {disc['codigo']} = {disc['calculo']['inicial']} (inicial) + {disc['calculo']['compras_completadas']} (compras) - {disc['calculo']['requisiciones_entregadas']} (requisiciones)"
    )

print("\n" + "-" * 120)
print("[CLASIFICACION DE PROBLEMAS]")
print("-" * 120)

# Clasificar discrepancias
faltante_stock = [
    d for d in data["discrepancias"] if d["diferencia"] < 0
]  # Stock muy bajo
exceso_stock = [
    d for d in data["discrepancias"] if d["diferencia"] > 0
]  # Stock muy alto

print(f"\nProductos con BAJO stock (diferencia negativa): {len(faltante_stock)}")
print(f"  - El sistema muestra menos stock del que debería tener")
print(
    f"  - Ejemplo: {faltante_stock[0]['codigo']} falta {abs(faltante_stock[0]['diferencia'])} unidades"
)

print(f"\nProductos con ALTO stock (diferencia positiva): {len(exceso_stock)}")
print(f"  - El sistema muestra más stock del que debería tener")
print(
    f"  - Ejemplo: {exceso_stock[0]['codigo']} sobra {exceso_stock[0]['diferencia']} unidades"
)

print("\n" + "-" * 120)
print("[FORMULAS Y OPERACIONES - VALIDACION]")
print("-" * 120)
print(
    """
FORMULA USADA: STOCK_FINAL = STOCK_INICIAL + COMPRAS_COMPLETADAS - REQUISICIONES_ENTREGADAS

CRITERIOS DE CALCULO:
✓ STOCK_INICIAL: Primer movimiento de tipo "Entrada" en la tabla movimientos_inventario
✓ COMPRAS_COMPLETADAS: Suma de cantidades en facturas con:
    - Estado: "Completada"
    - Detalle Estado: "Recibido" O "Parcial" (NO se cuentan "Pendiente" o "Sin marcar")
✓ REQUISICIONES_ENTREGADAS: Suma de cantidad_entregada en requisiciones con:
    - Estado: "Entregada"

VALIDACION: 
- La fórmula está siendo calculada CORRECTAMENTE en el script de auditoría
- Los calculos muestran que la lógica es correcta
- El problema NO es la fórmula, sino que:
  1. FAC-INICIAL no estaba marcada como "Completada" (REPARADO)
  2. Los movimientos de inventario de FAC-INICIAL no se crearon (PENDIENTE)
  3. Los detalles de facturas pueden tener estado "Pendiente" (necesita revisar manualmente)
"""
)

print("\n" + "-" * 120)
print("[RECOMENDACIONES INMEDIATAS]")
print("-" * 120)
print(
    """
1. REPARACION URGENTE:
   - Ejecutar script: procesar_fac_inicial_correctamente.py
   - Este script recreará todos los movimientos de inventario para FAC-INICIAL
   - Luego re-ejecutar: audit_inventory_complete.py

2. VERIFICACION MANUAL:
   - Revisar si hay facturas cuyos detalles están en estado "Pendiente"
   - Estas no se procesan automáticamente (por seguridad)
   - Deben cambiar a "Recibido" antes de procesar

3. INTEGRIDAD DE DATOS:
   - Después del paso 1, la exactitud debe aumentar a ~50-60%
   - Las discrepancias restantes serán por requisiciones o facturas sin procesar
   - Ejecutar verificación contra PDF: INVENTARIO_2025.pdf

4. AUDITORIA VISUAL:
   - Comparar el reporte con el PDF de inventario real
   - Identificar patrones de discrepancias
   - Determinar si son por:
     a) Datos incompletos en el sistema
     b) Procesos manuales no registrados
     c) Errores en la carga de datos inicial
"""
)

print("\n" + "=" * 120)
print(f"Reporte generado: {data['fecha_auditoria']}")
print("=" * 120 + "\n")
