#!/usr/bin/env python3
"""
Test simple de los endpoints reportes sin dependencias complejas
"""

import requests
import json
import time
from datetime import datetime

# Token para testing (en producción usar token real)
TOKEN = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpYXQiOjE2NzcyMzcwMDAsIm5iZiI6MTY3NzIzNzAwMCwianRpIjoiNDVhMzEzYTQtNGY3YS00YTdjLWIzZGUtY2ZhZjcxOGNlN2NjIiwiZXhwIjoxNjc3MzIzNDAwLCJpZGVudGl0eSI6InRlc3RfdXNlciIsImZyZXNoIjpmYWxzZSwidHlwZSI6ImFjY2VzcyJ9.DUMMY"

BASE_URL = "http://localhost:5000"


def test_endpoint(method, path, name):
    """Test un endpoint"""
    try:
        headers = {"Authorization": f"Bearer {TOKEN}"}
        url = f"{BASE_URL}{path}"

        print(f"\n[TEST] {name}")
        print(f"  URL: {path}")

        if method == "GET":
            response = requests.get(url, headers=headers, timeout=5)
        else:
            response = requests.post(url, headers=headers, timeout=5)

        status = response.status_code
        print(f"  Status: {status}")

        if status in [200, 201]:
            try:
                data = response.json()
                if isinstance(data, dict):
                    keys = list(data.keys())[:5]
                    print(f"  Keys: {keys}")
                    if "data" in data:
                        print(f"  Items: {len(data.get('data', []))} registros")
                print(f"  ✓ OK")
                return True
            except:
                print(f"  ✓ OK (sin JSON)")
                return True
        else:
            try:
                error = response.json()
                print(f"  Error: {error.get('error', 'Unknown')}")
            except:
                print(f"  Error: {response.text[:100]}")
            print(f"  ✗ FAIL")
            return False

    except requests.exceptions.ConnectionError:
        print(f"  ✗ FAIL: No server connection")
        return False
    except Exception as e:
        print(f"  ✗ FAIL: {str(e)}")
        return False


def main():
    print("\n" + "=" * 70)
    print("TEST ENDPOINTS REPORTES - FASE 2")
    print("=" * 70)

    endpoints = [
        ("GET", "/api/reportes/lotes-fifo?page=1&per_page=10", "Lotes FIFO"),
        (
            "GET",
            "/api/reportes/movimientos-detallados?page=1&per_page=10",
            "Movimientos Detallados",
        ),
        ("GET", "/api/reportes/balance-financiero?dias=30", "Balance Financiero"),
        ("GET", "/api/reportes/kpis", "KPIs"),
    ]

    results = []
    for method, path, name in endpoints:
        result = test_endpoint(method, path, name)
        results.append((name, result))
        time.sleep(0.5)

    # Resumen
    print("\n" + "=" * 70)
    print("RESUMEN")
    print("=" * 70)

    passed = sum(1 for _, r in results if r)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")

    print(f"\nTotal: {passed}/{total} endpoints funcionando")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
