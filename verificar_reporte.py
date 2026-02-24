#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import time

# Esperar a que Flask esté listo
time.sleep(3)

try:
    print("\n[*] Conectando al API...")
    resp = requests.get("http://localhost:5000/api/reportes/movimientos", timeout=5)

    if resp.status_code == 200:
        data = resp.json()["data"]
        print("\n=== VERIFICACION DE OBSERVACIONES EN REPORTE ===\n")

        # Mostrar primeros 5 de cada tipo
        tipos = {}
        for mov in data:
            tipo = mov["tipo"]
            if tipo not in tipos:
                tipos[tipo] = []
            if len(tipos[tipo]) < 2:
                tipos[tipo].append(mov)

        for tipo, movimientos in tipos.items():
            print(f"[{tipo}]")
            for mov in movimientos:
                obs = mov.get("observaciones", "(VACIO)")
                prod = mov.get("producto", "(sin producto)")[:30]
                print(f"  - {prod:30} -> {obs[:50]}")

        print(f"\n[Total] {len(data)} registros cargados")
        print("[OK] Reporte funcionando correctamente\n")
    else:
        print(f"[ERROR] Status code: {resp.status_code}")

except Exception as e:
    print(f"[ERROR] {type(e).__name__}: {e}")
