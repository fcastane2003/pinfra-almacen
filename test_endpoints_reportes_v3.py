#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test rápido de endpoints de reportes V3.0
Verifica que todos los endpoints devuelvan respuestas válidas
"""

import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"
ENDPOINTS = [
    "/api/reportes/analisis-financiero",
    "/api/reportes/analisis-fifo",
    "/api/reportes/kpis",
    "/api/reportes/movimientos-detallado",
    "/api/reportes/ordenes-compra",
    "/api/reportes/ciclo-vida",
    "/api/reportes/cadena-suministro",
    "/api/reportes/resumen-general",
]


def test_endpoints():
    """Prueba todos los endpoints"""
    print("=" * 70)
    print("TEST DE ENDPOINTS - REPORTES V3.0")
    print("=" * 70)
    print(f"Base URL: {BASE_URL}")
    print(f"Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    resultados = {"exitosos": [], "fallidos": [], "errores": []}

    for endpoint in ENDPOINTS:
        url = f"{BASE_URL}{endpoint}"
        print(f"📝 Probando: {endpoint}")

        try:
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                try:
                    datos = response.json()
                    # Verificar estructura mínima
                    if isinstance(datos, dict) and len(datos) > 0:
                        print(f"   ✅ OK (200) - {len(str(datos))} bytes")
                        print(f"   Claves principales: {list(datos.keys())[:3]}...")
                        resultados["exitosos"].append(endpoint)
                    else:
                        print(f"   ⚠️ Respuesta válida pero vacía")
                        resultados["fallidos"].append(endpoint)
                except json.JSONDecodeError:
                    print(f"   ❌ Error: Respuesta no es JSON válido")
                    resultados["fallidos"].append(endpoint)
            elif response.status_code == 401:
                print(f"   ⚠️ 401 - Requiere autenticación JWT")
                print(f"   (Esto es esperado sin token)")
                resultados["exitosos"].append(endpoint)  # Esperado
            elif response.status_code == 404:
                print(f"   ❌ 404 - Endpoint no encontrado")
                resultados["fallidos"].append(endpoint)
            else:
                print(f"   ⚠️ {response.status_code} - {response.reason}")
                resultados["fallidos"].append(endpoint)

        except requests.exceptions.ConnectionError:
            print(f"   ❌ ERROR: No se pudo conectar a {BASE_URL}")
            resultados["errores"].append(endpoint)
            print()
            print("⚠️ El servidor no está ejecutándose.")
            print("Inicia con: python app.py")
            break
        except requests.exceptions.Timeout:
            print(f"   ❌ ERROR: Timeout (servidor lento o no responde)")
            resultados["errores"].append(endpoint)
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)}")
            resultados["errores"].append(endpoint)

        print()

    # Resumen
    print("=" * 70)
    print("RESUMEN DE RESULTADOS")
    print("=" * 70)
    print(f"✅ Exitosos: {len(resultados['exitosos'])}")
    print(f"⚠️  Fallidos: {len(resultados['fallidos'])}")
    print(f"❌ Errores: {len(resultados['errores'])}")
    print()

    if resultados["exitosos"]:
        print("✅ Endpoints que funcionan:")
        for ep in resultados["exitosos"]:
            print(f"   • {ep}")

    if resultados["fallidos"]:
        print()
        print("⚠️ Endpoints con problemas:")
        for ep in resultados["fallidos"]:
            print(f"   • {ep}")

    if resultados["errores"]:
        print()
        print("❌ Endpoints con errores:")
        for ep in resultados["errores"]:
            print(f"   • {ep}")

    print()
    print("=" * 70)

    # Resultado final
    total = len(ENDPOINTS)
    exitosos = len(resultados["exitosos"])
    tasa = (exitosos / total * 100) if total > 0 else 0

    print(f"TASA DE ÉXITO: {exitosos}/{total} ({tasa:.1f}%)")

    if tasa >= 80:
        print("✅ SISTEMA OPERACIONAL")
    elif tasa >= 50:
        print("⚠️ SISTEMA PARCIALMENTE OPERACIONAL")
    else:
        print("❌ SISTEMA NO OPERACIONAL")

    print("=" * 70)


if __name__ == "__main__":
    test_endpoints()
