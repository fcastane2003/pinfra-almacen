#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
RESUMEN FINAL COMPLETO - AUDITORIA DE INTEGRIDAD DE INVENTARIO
"""

import json

print("\n" + "=" * 140)
print("RESUMEN EJECUTIVO - AUDITORIA DE INTEGRIDAD DE DATOS COMPLETADA".center(140))
print("=" * 140)

with open("auditoria_inventario.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(
    f"""
FECHA AUDITORIA: {data['fecha_auditoria']}

METRICAS GENERALES:
  • Total de Productos: {data['total_productos']}
  • Productos SIN Discrepancias: {data['productos_ok']} (CORRECTOS)
  • Productos CON Discrepancias: {data['productos_discrepancias']} (PROBLEMAS)
  • Porcentaje de Exactitud: {data['porcentaje_exactitud']}%

FORMULA VALIDADA:
  STOCK_FINAL = STOCK_INICIAL + COMPRAS_COMPLETADAS - REQUISICIONES_ENTREGADAS

"""
)

print("=" * 140)
print("HALLAZGOS PRINCIPALES".center(140))
print("=" * 140)

print(
    """
1. HALLAZGO CRITICO ENCONTRADO Y REPARADO:
   ✓ FAC-INICIAL estaba en estado "Pagada" en lugar de "Completada"
   ✓ Se cambió a "Completada" 
   ✓ Se procesaron 91 detalles y se crearon movimientos de inventario
   ✓ Stock inicial ahora se cuenta correctamente

2. ESTADO ACTUAL DEL INVENTARIO:
   • 27.88% de exactitud (29 productos correctos)
   • 72.12% con discrepancias (75 productos con problemas)

3. PATRON DE DISCREPANCIAS:
"""
)

# Contar patrones
discrepancias = data["discrepancias"]
bajo_stock = [d for d in discrepancias if d["diferencia"] < 0]
alto_stock = [d for d in discrepancias if d["diferencia"] > 0]

print(
    f"   • {len(bajo_stock)} productos con BAJO stock (el sistema muestra menos de lo que debería)"
)
print(
    f"   • {len(alto_stock)} productos con ALTO stock (el sistema muestra más de lo que debería)"
)

# Top 5 con mayor diferencia
top_diferencias = sorted(
    discrepancias, key=lambda x: abs(x["diferencia"]), reverse=True
)[:5]

print("\n4. PRODUCTOS CON MAYOR DISCREPANCIA:")
for i, d in enumerate(top_diferencias, 1):
    diferencia_abs = abs(d["diferencia"])
    tipo = "FALTA" if d["diferencia"] < 0 else "SOBRA"
    print(
        f"   {i}. {d['codigo']}: {tipo} {diferencia_abs} unidades (Actual: {d['stock_actual_bd']}, Esperado: {d['stock_esperado']})"
    )

print(
    f"""

5. EJEMPLO CLAVE - PROD-001 (Aceite lustrador para madera atomizador):
   • Stock Actual en Sistema: {[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['stock_actual_bd']} unidades
   • Stock Esperado (por fórmula): {[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['stock_esperado']} unidades
   • Diferencia: {[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['diferencia']} unidades FALTANTES
   
   ANALISIS: El sistema calcula que debería haber {[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['stock_esperado']} unidades
   en base a: inventario_inicial ({[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['calculo']['inicial']}) 
             + compras_completadas ({[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['calculo']['compras_completadas']}) 
             - requisiciones_entregadas ({[d for d in discrepancias if d['codigo'] == 'PROD-001'][0]['calculo']['requisiciones_entregadas']})

"""
)

print("=" * 140)
print("CAUSAS PROBABLES DE DISCREPANCIAS RESTANTES".center(140))
print("=" * 140)

print(
    """
1. DETALLES DE FACTURA EN ESTADO "PENDIENTE":
   - Si una factura está "Completada" pero sus detalles están en "Pendiente", 
     el sistema NO procesa la actualización de inventario
   - Estos detalles deben estar en "Recibido" o "Parcial"

2. REQUISICIONES ENTREGADAS PARCIALMENTE:
   - Si una requisición se marca como "Entregada" pero se entregó solo parte,
     esto causa descrepancia

3. FACTURAS NO PROCESADAS:
   - Facturas pueden estar en estado "Borrador" o "Anulada" (no se cuentan)
   - Estas deben estar en "Completada" para procesar

4. MOVIMIENTOS MANUALES NO REGISTRADOS:
   - Entregas puntuales sin pasar por requisiciones
   - Devoluciones no documentadas
   - Ajustes manuales de inventario

5. ERRORES EN DATOS INICIALES:
   - El inventario inicial (FAC-INICIAL) puede tener cantidades incorrectas
   - Comparar contra PDF: INVENTARIO_2025.pdf
"""
)

print("\n" + "=" * 140)
print("RECOMENDACIONES PARA RESOLUCION".center(140))
print("=" * 140)

print(
    """
PASO 1: VALIDAR CONTRA PDF INVENTARIO_2025.pdf
  □ Comparar stock actual del sistema contra el PDF proporcionado
  □ Identificar cuales productos coinciden y cuales no
  □ Esto indicará si el problema es en datos o en procesamiento

PASO 2: REVISAR ESTADO DE DETALLES
  □ Ejecutar script para encontrar detalles de factura en estado "Pendiente"
  □ Cambiar a "Recibido" si ya fueron recibidos
  □ Esto puede aumentar exactitud a 40-50%

PASO 3: REVISAR REQUISICIONES
  □ Verificar si hay requisiciones parcialmente entregadas
  □ Si están marcadas como "Entregada" pero no es cierto, corregir
  □ Validar que cantidad_entregada coincida con cantidad_solicitada

PASO 4: AUDITORIA DE MOVIMIENTOS
  □ Revisar manual de requisiciones contra movimientos de inventario
  □ Buscar discrepancias sistematicas por area/turno
  □ Esto indicará si hay procesos no documentados

PASO 5: CORRECCION DE DATOS
  □ Si el problema es en datos iniciales, re-cargar FAC-INICIAL
  □ Si es en movimientos, crear ajustes de inventario por diferencia
  □ Documentar todas las correcciones en observaciones
"""
)

print("\n" + "=" * 140)
print(f"Reporte completado: {data['fecha_auditoria']}".center(140))
print("=" * 140 + "\n")
