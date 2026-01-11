#!/usr/bin/env python3
"""
Test script para verificar que los endpoints de reportes retornan todos los datos correctamente
"""
import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"
HEADERS = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc2NzczMjk5NywianRpIjoiYTlhZTAzYzktZWRhMS00ZGIzLWFmZTktMmMwN2JlMjgzZjczIiwidHlwZSI6ImFjY2VzcyIsInN1YiI6IjEiLCJuYmYiOjE3Njc3MzI5OTcsImV4cCI6MTc2Nzc2MTc5N30.stW6MKJ96TmpED0UeoblW5oOmNnBYsDrEzpny3RgRwY"
}

print("=" * 80)
print("PRUEBA DE ENDPOINTS DE REPORTES MEJORADOS")
print("=" * 80)

# Test 1: KPIs Avanzados con todos los productos
print("\n1. ENDPOINT: /api/reportes/kpis-avanzados")
print("-" * 80)
try:
    r = requests.get(
        f"{BASE_URL}/api/reportes/kpis-avanzados", headers=HEADERS, timeout=10
    )
    if r.status_code == 200:
        data = r.json()
        productos = data.get("productos", [])
        print(f"✓ Status: {r.status_code}")
        print(f"✓ Productos en tabla: {len(productos)}")
        print(f"✓ KPIs presentes: {list(data.get('kpis', {}).keys())}")
        if len(productos) > 0:
            print(f"  - Primer producto: {productos[0].get('nombre')}")
            print(f"  - Último producto: {productos[-1].get('nombre')}")
            print(f"  ✓ ÉXITO: Se retornan {len(productos)} productos")
        else:
            print(f"  ✗ ERROR: No hay productos en la respuesta")
    else:
        print(f"✗ Status: {r.status_code}")
except Exception as e:
    print(f"✗ Excepción: {e}")

# Test 2: Balance Financiero con desglose por producto
print("\n2. ENDPOINT: /api/reportes/balance-financiero")
print("-" * 80)
try:
    r = requests.get(
        f"{BASE_URL}/api/reportes/balance-financiero", headers=HEADERS, timeout=10
    )
    if r.status_code == 200:
        data = r.json()
        por_producto = data.get("por_producto", [])
        resumen = data.get("resumen", {})
        print(f"✓ Status: {r.status_code}")
        print(f"✓ Desglose por producto: {len(por_producto)} registros")
        print(f"✓ Resumen - Total Entradas: ${resumen.get('total_entradas', 0):,.2f}")
        print(f"✓ Resumen - Total Salidas: ${resumen.get('total_salidas', 0):,.2f}")
        if len(por_producto) > 0:
            print(f"  ✓ ÉXITO: Se retorna desglose de {len(por_producto)} productos")
        else:
            print(f"  ⚠ Aviso: No hay desglose por producto")
    else:
        print(f"✗ Status: {r.status_code}")
except Exception as e:
    print(f"✗ Excepción: {e}")

# Test 3: Requisiciones Desglosadas
print("\n3. ENDPOINT: /api/reportes/requisiciones-desglosadas")
print("-" * 80)
try:
    r = requests.get(
        f"{BASE_URL}/api/reportes/requisiciones-desglosadas",
        headers=HEADERS,
        timeout=10,
    )
    if r.status_code == 200:
        data = r.json()
        requisiciones = data.get("requisiciones", [])
        print(f"✓ Status: {r.status_code}")
        print(f"✓ Total requisiciones: {data.get('total_requisiciones', 0)}")
        print(f"✓ Total general: ${data.get('total_general', 0):,.2f}")
        print(f"✓ Requisiciones en lista: {len(requisiciones)}")
        if len(requisiciones) > 0:
            req = requisiciones[0]
            print(f"  - Primera requisición #{req.get('numero')}")
            print(f"  - Items: {len(req.get('items', []))}")
            print(f"  - Valor: ${req.get('valor_total', 0):,.2f}")
            print(f"  ✓ ÉXITO: Se retornan {len(requisiciones)} requisiciones")
        else:
            print(f"  ⚠ Aviso: No hay requisiciones entregadas")
    else:
        print(f"✗ Status: {r.status_code}")
except Exception as e:
    print(f"✗ Excepción: {e}")

print("\n" + "=" * 80)
print("RESUMEN DE PRUEBAS COMPLETADO")
print("=" * 80)
