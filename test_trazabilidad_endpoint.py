#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar respuesta de la API de trazabilidad
"""
import requests
import json

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTczNjQyNDQ2MCwianRpIjoiYWZjMzg5ZWQtN2RlMS00MGE5LTlmZDctMTJmZjIxNDQzYjY4IiwidHlwZSI6ImFjY2VzcyIsInN1YiI6MSwiY3NyZl90b2tlbiI6ImZhOTA4Y2FmLWQyYzAtNGQyNi1hMzYyLWM0YzBmNDE5MzJiZSJ9.qK7MGMYP0VEZBxRU3IpSzg2iVmKDu90HPtPAH_w82Io"

headers = {"Authorization": f"Bearer {token}"}

try:
    response = requests.get(
        "http://localhost:5000/api/inventario/trazabilidad/resumen/65",
        headers=headers,
        timeout=10,
    )

    if response.status_code == 200:
        data = response.json()
        print("✅ RESPUESTA DEL ENDPOINT:\n")

        print("\n📊 ÚLTIMAS 5 SALIDAS:")
        print("=" * 100)

        salidas = data.get("salidas_recientes", [])

        if salidas:
            for i, salida in enumerate(salidas, 1):
                print(f"\n{i}. {salida.get('numero_requisicion', 'N/A')}")
                print(f"   Fecha: {salida.get('fecha', 'N/A')}")
                print(f"   Usuario: {salida.get('usuario', 'N/A')}")
                print(f"   Cantidad: {salida.get('cantidad', 'N/A')}")
                print(f"   Lote: {salida.get('numero_lote', 'N/A')}")
        else:
            print("No hay salidas registradas")

    else:
        print(f"❌ Error {response.status_code}: {response.text}")

except Exception as e:
    print(f"❌ Error de conexión: {e}")
