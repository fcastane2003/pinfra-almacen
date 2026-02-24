#!/usr/bin/env python
import json
from app import app

app.config["TESTING"] = True
client = app.test_client()

response = client.get("/api/reportes/analisis-peps-fifo")
print(f"Status: {response.status_code}")
resultado = response.get_json()
if resultado:
    print(f'Success: {resultado.get("success")}')
    print(
        f'Productos analizados: {resultado.get("resumen", {}).get("productos_analizados")}'
    )

    if resultado.get("data"):
        print(f"\n✓ Primeros 2 productos:")
        for i, p in enumerate(resultado["data"][:2]):
            print(f'\n  {i+1}. {p["nombre"]} ({p["sku"]})')
            print(
                f'     Stock: {p["stock_actual"]} | Costo Unit: ${p["costo_unitario"]}'
            )
            print(f'     Valor Total: ${p["valor_total_inventario"]}')
            print(f'     Lotes: {len(p["lotes"])}')
            if p["lotes"]:
                for j, l in enumerate(p["lotes"][:2]):
                    print(
                        f'       {j+1}. {l["codigo_lote"]} | {l["cantidad"]} unidades @ ${l["costo_unitario"]} = ${l["valor_lote"]}'
                    )
    else:
        print("No data returned")
else:
    print(f"Error Response: {response.data.decode()}")
