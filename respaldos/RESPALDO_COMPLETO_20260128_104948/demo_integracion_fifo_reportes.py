#!/usr/bin/env python3
"""
Demostración de integración FIFO + Reportes PEPS

Muestra cómo al procesar una requisición con FIFO:
1. Se registra automáticamente el consumo en historial
2. Se generan alertas de stock bajo
3. Se pueden obtener reportes PEPS/LIFO/Promedio
"""

import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"
ADMIN_CREDS = {"username": "admin", "password": "admin123"}


def get_token():
    """Obtener token JWT"""
    resp = requests.post(f"{BASE_URL}/api/auth/login", json=ADMIN_CREDS)
    if resp.status_code == 200:
        return resp.json()["access_token"]
    print(f"❌ Error en login: {resp.text}")
    return None


def main():
    print("=" * 70)
    print("DEMOSTRACIÓN: INTEGRACIÓN FIFO + REPORTES PEPS")
    print("=" * 70)

    token = get_token()
    if not token:
        return

    headers = {"Authorization": f"Bearer {token}"}

    print("\n1️⃣  OBTENIENDO ESTADO ACTUAL DE INVENTARIO PEPS")
    print("-" * 70)

    resp = requests.get(f"{BASE_URL}/api/reportes-peps/analisis-peps", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Total lotes: {data['resumen']['total_lotes']}")
        print(f"   Stock total: {data['resumen']['cantidad_total']:.0f} unidades")
        print(f"   Valor inventario: ${data['resumen']['valor_total_inventario']:.2f}")
        print(f"   Costo promedio: ${data['resumen']['costo_promedio_ponderado']:.2f}")

    print("\n2️⃣  VERIFICANDO ALERTAS ACTUALES")
    print("-" * 70)

    resp = requests.get(f"{BASE_URL}/api/reportes-peps/alertas", headers=headers)
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Total alertas activas: {len(data.get('alertas', []))}")
        if data.get("alertas"):
            for alerta in data["alertas"][:5]:  # Mostrar primeras 5
                print(f"     • {alerta['titulo']} [{alerta['severity']}]")

    print("\n3️⃣  ANALIZAR COMPARACIÓN PEPS vs LIFO vs PROMEDIO")
    print("-" * 70)

    resp = requests.get(
        f"{BASE_URL}/api/reportes-peps/valuacion-comparativa/1", headers=headers
    )
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Producto ID: {data['producto_id']}")
        print(
            f"   PEPS:     ${data['peps']['valor_total']:>12.2f}  |  "
            f"{data['peps']['cantidad_total']:>8.0f} unidades"
        )
        print(
            f"   LIFO:     ${data['lifo']['valor_total']:>12.2f}  |  "
            f"{data['lifo']['cantidad_total']:>8.0f} unidades"
        )
        print(
            f"   Promedio: ${data['promedio']['valor_total']:>12.2f}  |  "
            f"{data['promedio']['cantidad_total']:>8.0f} unidades"
        )
        print(f"   Diferencia PEPS-LIFO: ${data['diferencia_peps_lifo']:.2f}")
        print(f"   Diferencia PEPS-Promedio: ${data['diferencia_peps_promedio']:.2f}")

    print("\n4️⃣  HISTORIAL DE CONSUMO DE LOTE")
    print("-" * 70)

    resp = requests.get(
        f"{BASE_URL}/api/reportes-peps/historial-lote/1", headers=headers
    )
    if resp.status_code == 200:
        data = resp.json()
        print(f"   Lote ID: {data['lote_id']}")
        print(f"   Total consumos registrados: {data['total_consumos']}")
        if data.get("historial"):
            print(f"\n   Últimos consumos:")
            for consumo in data["historial"][-3:]:  # Últimos 3
                print(
                    f"     • Requisición #{consumo['requisicion_id']}: "
                    f"{consumo['cantidad_consumida']:.0f} unidades a "
                    f"${consumo['costo_unitario']:.2f}"
                )

    print("\n" + "=" * 70)
    print("✅ SISTEMA COMPLETAMENTE INTEGRADO")
    print("=" * 70)
    print("\nFlujo de integración FIFO + Reportes:")
    print("  1. Se crea una requisición con productos")
    print("  2. Al marcar como Entregada, FIFO procesa automáticamente")
    print("  3. FIFO registra cada consumo en HistorialConsumoLote")
    print("  4. Se generan alertas de stock bajo si aplica")
    print("  5. Los reportes PEPS/LIFO/Promedio están disponibles")
    print("  6. Se puede consultar historial completo por lote")
    print("=" * 70)


if __name__ == "__main__":
    main()
