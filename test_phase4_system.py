"""
Phase 4 - System Testing Script
Test todas las funcionalidades del sistema y reporta errores
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://127.0.0.1:5000"
TEST_RESULTS = []


def test_endpoint(
    method, endpoint, data=None, headers=None, expected_status=200, auth_token=None
):
    """Test un endpoint y reporta resultado"""
    full_url = f"{BASE_URL}{endpoint}"

    if headers is None:
        headers = {"Content-Type": "application/json"}

    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"

    try:
        if method == "GET":
            r = requests.get(full_url, headers=headers, timeout=5)
        elif method == "POST":
            r = requests.post(full_url, json=data, headers=headers, timeout=5)
        elif method == "PUT":
            r = requests.put(full_url, json=data, headers=headers, timeout=5)
        elif method == "DELETE":
            r = requests.delete(full_url, headers=headers, timeout=5)

        success = r.status_code == expected_status
        status = "✅" if success else "⚠️"

        result = {
            "status": status,
            "endpoint": endpoint,
            "method": method,
            "expected": expected_status,
            "actual": r.status_code,
            "success": success,
            "response_size": len(r.content),
            "error": None,
        }

        # Si hay error y status != 200, intentar extraer mensaje
        if r.status_code >= 400:
            try:
                result["error"] = r.json().get("error", r.text[:100])
            except:
                result["error"] = r.text[:100]

        TEST_RESULTS.append(result)
        print(f"{status} {method:6} {endpoint:50} → {r.status_code}")
        return r, success

    except requests.exceptions.Timeout:
        result = {
            "status": "❌",
            "endpoint": endpoint,
            "method": method,
            "expected": expected_status,
            "actual": None,
            "success": False,
            "response_size": 0,
            "error": "TIMEOUT",
        }
        TEST_RESULTS.append(result)
        print(f"❌ {method:6} {endpoint:50} → TIMEOUT")
        return None, False

    except Exception as e:
        result = {
            "status": "❌",
            "endpoint": endpoint,
            "method": method,
            "expected": expected_status,
            "actual": None,
            "success": False,
            "response_size": 0,
            "error": str(e),
        }
        TEST_RESULTS.append(result)
        print(f"❌ {method:6} {endpoint:50} → ERROR: {str(e)}")
        return None, False


def main():
    print("=" * 80)
    print("PHASE 4 - SYSTEM TESTING")
    print("=" * 80)
    print()

    # 1. Test Health Endpoints
    print("1. Health & Monitoring Endpoints")
    print("-" * 80)
    test_endpoint("GET", "/health")
    test_endpoint("GET", "/api/health")
    test_endpoint("GET", "/api/status")
    test_endpoint("GET", "/metrics")
    test_endpoint("GET", "/api/metrics")
    test_endpoint("GET", "/api/version")
    test_endpoint("GET", "/api/monitoring/ready")
    test_endpoint("GET", "/api/monitoring/alive")
    print()

    # 2. Authentication
    print("2. Authentication")
    print("-" * 80)
    login_data = {"username": "admin", "password": "admin123"}
    r, success = test_endpoint(
        "POST", "/api/auth/test-login", data=login_data, expected_status=200
    )

    token = None
    if success and r:
        try:
            resp_json = r.json()
            token = resp_json.get("access_token")
            print(f"   Token obtained: {token[:30]}...")
        except:
            pass
    print()

    if not token:
        print("❌ Could not obtain auth token. Skipping authenticated tests.")
        return

    # 3. Core Business Endpoints
    print("3. Core Business Endpoints (Autenticados)")
    print("-" * 80)
    test_endpoint("GET", "/api/usuarios", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/inventario", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/requisiciones", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/compras", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/proveedores", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/sistema/info", auth_token=token, expected_status=200)
    print()

    # 4. Create Operations
    print("4. Create Operations (POST)")
    print("-" * 80)
    # Test crear requisición
    req_data = {
        "numero": "REQ-TEST-001",
        "descripcion": "Test requisition",
        "cantidad": 10,
        "estado": "PENDIENTE",
    }
    test_endpoint(
        "POST",
        "/api/requisiciones",
        data=req_data,
        auth_token=token,
        expected_status=201,
    )
    print()

    # 5. Reports
    print("5. Reporting Endpoints")
    print("-" * 80)
    test_endpoint(
        "GET", "/api/reportes/dashboard", auth_token=token, expected_status=200
    )
    test_endpoint(
        "GET", "/api/reportes/requisiciones", auth_token=token, expected_status=200
    )
    test_endpoint("GET", "/api/reportes/compras", auth_token=token, expected_status=200)
    print()

    # 6. Admin Operations
    print("6. Admin Operations")
    print("-" * 80)
    test_endpoint("GET", "/api/configuracion", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/alertas", auth_token=token, expected_status=200)
    test_endpoint("GET", "/api/modulos", auth_token=token, expected_status=200)
    print()

    # Summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)

    total = len(TEST_RESULTS)
    passed = sum(1 for r in TEST_RESULTS if r["success"])
    failed = total - passed

    print(f"Total Tests: {total}")
    print(f"✅ Passed:   {passed}")
    print(f"❌ Failed:   {failed}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    print()

    if failed > 0:
        print("FAILED TESTS:")
        print("-" * 80)
        for r in TEST_RESULTS:
            if not r["success"]:
                print(f"  ❌ {r['method']:6} {r['endpoint']:50}")
                if r["error"]:
                    print(f"     Error: {r['error']}")
                print(f"     Expected: {r['expected']}, Got: {r['actual']}")
        print()

    # Save detailed results
    with open("TEST_RESULTS_PHASE4.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "timestamp": datetime.utcnow().isoformat(),
                "total": total,
                "passed": passed,
                "failed": failed,
                "success_rate": passed / total * 100,
                "results": TEST_RESULTS,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )

    print(f"✅ Detailed results saved to: TEST_RESULTS_PHASE4.json")


if __name__ == "__main__":
    main()
