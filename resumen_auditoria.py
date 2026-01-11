#!/usr/bin/env python
# -*- coding: utf-8 -*-
import json

with open("auditoria_inventario.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("=" * 100)
print("RESUMEN AUDITORIA DE INTEGRIDAD DE DATOS")
print("=" * 100)
print(f"\nTotal de productos: {data['total_productos']}")
print(f"Productos correctos: {data['productos_ok']}")
print(f"Productos con discrepancias: {data['productos_discrepancias']}")
print(f"Porcentaje de exactitud: {data['porcentaje_exactitud']}%")

print("\n" + "=" * 100)
print("PRIMEROS 10 PRODUCTOS CON DISCREPANCIAS")
print("=" * 100 + "\n")

for i, disc in enumerate(data["discrepancias"][:10], 1):
    print(f"{i}. {disc['codigo']} - {disc['nombre']}")
    print(f"   Stock Actual: {disc['stock_actual_bd']}")
    print(f"   Stock Esperado: {disc['stock_esperado']}")
    print(f"   Diferencia: {disc['diferencia']}")
    print(f"   Cálculo: {disc['calculo']['formula']}")
    print()

print("=" * 100)
print(f"Total de discrepancias: {len(data['discrepancias'])}")
