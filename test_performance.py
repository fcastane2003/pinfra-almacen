#!/usr/bin/env python
"""
FASE 4: Performance Testing
============================

Script para validar performance del sistema:
1. Tiempo de respuesta de endpoints
2. Tiempo de carga del frontend
3. Uso de memoria
4. Carga simultánea de usuarios
5. Optimización de queries

Status: En ejecución
"""

import requests
import json
import time
import psutil
import os
from datetime import datetime, timedelta
import sys

# Configuración
BASE_URL = "http://localhost:5000"
TIMEOUT = 30

# Thresholds (límites aceptables)
THRESHOLDS = {
    "api_response": 500,  # ms
    "page_load": 2000,  # ms
    "memory": 300,  # MB
    "cpu": 50,  # %
}

# Colores para output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


class PerformanceTestRunner:
    """Runner para pruebas de performance"""

    def __init__(self):
        self.session = requests.Session()
        self.tests_passed = 0
        self.tests_failed = 0
        self.metrics = []
        self.process = None

        # Obtener proceso del servidor Flask
        try:
            for proc in psutil.process_iter(["pid", "name"]):
                if "python" in proc.name().lower() or "flask" in proc.name().lower():
                    self.process = proc
                    break
        except:
            pass

    def log(self, message, level="INFO"):
        """Log de mensajes con formato"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        if level == "PASS":
            print(f"{GREEN}✓ [{timestamp}] {message}{RESET}")
        elif level == "FAIL":
            print(f"{RED}✗ [{timestamp}] {message}{RESET}")
        elif level == "WARN":
            print(f"{YELLOW}⚠ [{timestamp}] {message}{RESET}")
        elif level == "INFO":
            print(f"{BLUE}ℹ [{timestamp}] {message}{RESET}")
        else:
            print(f"[{timestamp}] {message}")

    def test(self, name, condition, actual_value="", threshold="", metric_type=""):
        """Registrar un test"""
        if condition:
            self.log(
                f"TEST: {name} - {actual_value}{' ' + threshold if threshold else ''}",
                "PASS",
            )
            self.tests_passed += 1
            if metric_type:
                self.metrics.append((name, actual_value, "PASS"))
        else:
            self.log(
                f"TEST: {name} - {actual_value}{' ' + threshold if threshold else ''}",
                "FAIL",
            )
            self.tests_failed += 1
            if metric_type:
                self.metrics.append((name, actual_value, "FAIL"))

    # ==================== TEST 1: API RESPONSE TIMES ====================

    def test_api_response_times(self):
        """Prueba tiempos de respuesta del API"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 1: TIEMPOS DE RESPUESTA API", "INFO")
        self.log("=" * 70, "INFO")

        endpoints = [
            ("GET", "/api/inventario/productos", None),
            ("GET", "/api/compras/proveedores", None),
            ("GET", "/api/requisiciones", None),
            (
                "GET",
                "/api/reportes/trazabilidad-fifo",
                {
                    "fecha_desde": (datetime.now() - timedelta(days=30)).strftime(
                        "%Y-%m-%d"
                    )
                },
            ),
        ]

        for method, path, params in endpoints:
            self.log(f"\nTest: {method} {path}")

            times = []
            for i in range(3):  # 3 intentos para promediar
                try:
                    start = time.time()

                    if method == "GET":
                        r = self.session.get(
                            f"{BASE_URL}{path}", params=params, timeout=TIMEOUT
                        )

                    elapsed_ms = (time.time() - start) * 1000
                    times.append(elapsed_ms)

                    self.log(
                        f"  Intento {i+1}: {elapsed_ms:.2f}ms - Status: {r.status_code}",
                        "INFO",
                    )

                except Exception as e:
                    self.log(f"  Intento {i+1}: ERROR - {str(e)[:50]}", "FAIL")
                    return

            # Promediar
            avg_time = sum(times) / len(times)
            is_ok = avg_time <= THRESHOLDS["api_response"]

            self.test(
                f"API Response Time: {path}",
                is_ok,
                f"{avg_time:.2f}ms",
                f"(target: <{THRESHOLDS['api_response']}ms)",
                metric_type="performance",
            )

    # ==================== TEST 2: PAGE LOAD TIMES ====================

    def test_page_load_times(self):
        """Prueba tiempos de carga de páginas"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 2: TIEMPOS DE CARGA DE PÁGINAS", "INFO")
        self.log("=" * 70, "INFO")

        pages = [
            ("/", "Home"),
            ("/login", "Login"),
            ("/dashboard", "Dashboard"),
            ("/reportes", "Reportes"),
        ]

        for path, name in pages:
            self.log(f"\nTest: GET {name} ({path})")

            times = []
            for i in range(3):  # 3 intentos
                try:
                    start = time.time()

                    r = self.session.get(f"{BASE_URL}{path}", timeout=TIMEOUT)

                    elapsed_ms = (time.time() - start) * 1000
                    times.append(elapsed_ms)

                    self.log(
                        f"  Intento {i+1}: {elapsed_ms:.2f}ms - Status: {r.status_code}",
                        "INFO",
                    )

                except Exception as e:
                    self.log(f"  Intento {i+1}: {elapsed_ms:.2f}ms - ERROR", "WARN")

            # Promediar
            avg_time = sum(times) / len(times)
            is_ok = avg_time <= THRESHOLDS["page_load"]

            self.test(
                f"Page Load Time: {name}",
                is_ok,
                f"{avg_time:.2f}ms",
                f"(target: <{THRESHOLDS['page_load']}ms)",
                metric_type="performance",
            )

    # ==================== TEST 3: MEMORY USAGE ====================

    def test_memory_usage(self):
        """Prueba uso de memoria"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 3: USO DE MEMORIA", "INFO")
        self.log("=" * 70, "INFO")

        try:
            # Obtener proceso del servidor
            if not self.process:
                self.log("⚠ No se encontró proceso Flask para medir memoria", "WARN")
                return

            # Medir memoria base
            self.log("Medición 1: Memoria base")
            self.process.refresh_memory_info()
            memory_mb = self.process.memory_info().rss / 1024 / 1024
            self.log(f"  Memory: {memory_mb:.2f} MB", "INFO")

            # Hacer requests para aumentar memoria
            self.log("Haciendo 20 requests para medir pico de memoria...")
            for i in range(20):
                try:
                    self.session.get(
                        f"{BASE_URL}/api/inventario/productos", timeout=TIMEOUT
                    )
                    if (i + 1) % 5 == 0:
                        self.log(f"  {i+1}/20 requests completados", "INFO")
                except:
                    pass

            # Medir memoria después
            self.log("Medición 2: Memoria después de requests")
            time.sleep(1)
            self.process.refresh_memory_info()
            memory_mb = self.process.memory_info().rss / 1024 / 1024
            self.log(f"  Memory: {memory_mb:.2f} MB", "INFO")

            is_ok = memory_mb <= THRESHOLDS["memory"]

            self.test(
                "Memory Usage",
                is_ok,
                f"{memory_mb:.2f}MB",
                f"(target: <{THRESHOLDS['memory']}MB)",
                metric_type="performance",
            )

        except Exception as e:
            self.log(f"Error al medir memoria: {str(e)}", "WARN")

    # ==================== TEST 4: CPU USAGE ====================

    def test_cpu_usage(self):
        """Prueba uso de CPU"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 4: USO DE CPU", "INFO")
        self.log("=" * 70, "INFO")

        try:
            if not self.process:
                self.log("⚠ No se encontró proceso Flask para medir CPU", "WARN")
                return

            self.log("Medición de CPU durante 10 requests...")

            # CPU inicial
            self.process.cpu_percent()
            time.sleep(0.5)

            # Hacer requests
            start_time = time.time()
            for i in range(10):
                try:
                    self.session.get(
                        f"{BASE_URL}/api/inventario/productos", timeout=TIMEOUT
                    )
                except:
                    pass

            # CPU durante requests
            cpu_percent = self.process.cpu_percent()
            elapsed = time.time() - start_time

            self.log(f"  CPU durante requests: {cpu_percent:.1f}%", "INFO")
            self.log(f"  Tiempo total: {elapsed:.2f}s", "INFO")

            is_ok = cpu_percent <= THRESHOLDS["cpu"]

            self.test(
                "CPU Usage",
                is_ok,
                f"{cpu_percent:.1f}%",
                f"(target: <{THRESHOLDS['cpu']}%)",
                metric_type="performance",
            )

        except Exception as e:
            self.log(f"Error al medir CPU: {str(e)}", "WARN")

    # ==================== TEST 5: CONCURRENT REQUESTS ====================

    def test_concurrent_requests(self):
        """Prueba requests concurrentes"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 5: REQUESTS CONCURRENTES", "INFO")
        self.log("=" * 70, "INFO")

        import threading

        concurrent_levels = [10, 25, 50]

        for concurrent in concurrent_levels:
            self.log(f"\nTest: {concurrent} requests concurrentes")

            results = {"success": 0, "errors": 0, "times": []}

            def make_request(index):
                try:
                    start = time.time()
                    r = requests.get(
                        f"{BASE_URL}/api/inventario/productos", timeout=TIMEOUT
                    )
                    elapsed = (time.time() - start) * 1000

                    if r.status_code == 200 or r.status_code == 401:
                        results["success"] += 1
                        results["times"].append(elapsed)
                    else:
                        results["errors"] += 1
                except:
                    results["errors"] += 1

            # Crear threads
            threads = []
            for i in range(concurrent):
                t = threading.Thread(target=make_request, args=(i,))
                threads.append(t)

            # Ejecutar
            start = time.time()
            for t in threads:
                t.start()

            for t in threads:
                t.join()

            total_time = time.time() - start
            avg_time = (
                sum(results["times"]) / len(results["times"]) if results["times"] else 0
            )

            self.log(f"  ✓ Exitosos: {results['success']}/{concurrent}", "PASS")
            self.log(
                f"  ✗ Errores: {results['errors']}/{concurrent}",
                "INFO" if results["errors"] == 0 else "WARN",
            )
            self.log(f"  Tiempo promedio: {avg_time:.2f}ms", "INFO")
            self.log(f"  Tiempo total: {total_time:.2f}s", "INFO")

            # Criterio: >90% debe ser exitoso
            success_rate = (results["success"] / concurrent) * 100
            is_ok = success_rate >= 90

            self.test(
                f"Concurrent Load: {concurrent} usuarios",
                is_ok,
                f"{success_rate:.1f}% éxito",
                f"(target: >=90%)",
                metric_type="performance",
            )

    # ==================== TEST 6: QUERY PERFORMANCE ====================

    def test_query_performance(self):
        """Prueba performance de queries"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 6: PERFORMANCE DE QUERIES", "INFO")
        self.log("=" * 70, "INFO")

        # Parámetros que podrían afectar performance
        test_cases = [
            {"name": "Sin filtros", "params": {}},
            {
                "name": "Con rango de fechas",
                "params": {
                    "fecha_desde": (datetime.now() - timedelta(days=30)).strftime(
                        "%Y-%m-%d"
                    ),
                    "fecha_hasta": datetime.now().strftime("%Y-%m-%d"),
                },
            },
            {"name": "Con filtro de producto", "params": {"producto": "1"}},
            {
                "name": "Con todos los filtros",
                "params": {
                    "fecha_desde": (datetime.now() - timedelta(days=30)).strftime(
                        "%Y-%m-%d"
                    ),
                    "fecha_hasta": datetime.now().strftime("%Y-%m-%d"),
                    "producto": "1",
                    "lote": "LOTE",
                    "estado": "activo",
                },
            },
        ]

        for test_case in test_cases:
            self.log(f"\nTest: Query - {test_case['name']}")

            try:
                start = time.time()

                r = self.session.get(
                    f"{BASE_URL}/api/reportes/trazabilidad-fifo",
                    params=test_case["params"],
                    timeout=TIMEOUT,
                )

                elapsed_ms = (time.time() - start) * 1000

                # Intentar obtener count de resultados
                result_count = 0
                try:
                    data = r.json()
                    result_count = len(data.get("data", []))
                except:
                    pass

                self.log(
                    f"  Response: {elapsed_ms:.2f}ms - {result_count} records - Status: {r.status_code}",
                    "INFO",
                )

                is_ok = elapsed_ms <= THRESHOLDS["api_response"]

                self.test(
                    f"Query Performance: {test_case['name']}",
                    is_ok,
                    f"{elapsed_ms:.2f}ms ({result_count} records)",
                    f"(target: <{THRESHOLDS['api_response']}ms)",
                    metric_type="performance",
                )

            except Exception as e:
                self.log(f"  Error: {str(e)[:50]}", "FAIL")

    # ==================== UTILIDADES ====================

    def run_all_performance_tests(self):
        """Ejecutar todos los tests de performance"""
        self.log("\n" + "=" * 80, "INFO")
        self.log("INICIANDO TESTING DE PERFORMANCE", "INFO")
        self.log("=" * 80, "INFO")

        start_time = time.time()

        # Verificar servidor disponible
        try:
            r = requests.get(f"{BASE_URL}/api/status", timeout=5)
            self.log(f"✓ Servidor disponible (status: {r.status_code})", "PASS")
        except:
            self.log(f"✗ ERROR: Servidor no disponible en {BASE_URL}", "FAIL")
            return False

        # Ejecutar tests
        self.test_api_response_times()
        self.test_page_load_times()
        self.test_memory_usage()
        self.test_cpu_usage()
        self.test_concurrent_requests()
        self.test_query_performance()

        # Resumen
        elapsed = time.time() - start_time
        self.print_summary(elapsed)

        return self.tests_failed == 0

    def print_summary(self, elapsed):
        """Imprimir resumen de resultados"""
        self.log("\n" + "=" * 80, "INFO")
        self.log("RESUMEN DE TESTING DE PERFORMANCE", "INFO")
        self.log("=" * 80, "INFO")

        total = self.tests_passed + self.tests_failed

        self.log(f"\nResultados:")
        self.log(f"  ✓ Tests pasados: {self.tests_passed}/{total}", "PASS")
        self.log(
            f"  ✗ Tests fallidos: {self.tests_failed}/{total}",
            "PASS" if self.tests_failed == 0 else "FAIL",
        )

        # Mostrar tabla de métricas
        if self.metrics:
            self.log("\nMétricas:", "INFO")
            for metric_name, value, status in self.metrics:
                color = GREEN if status == "PASS" else RED
                symbol = "✓" if status == "PASS" else "✗"
                print(f"{color}{symbol} {metric_name}: {value}{RESET}")

        self.log(f"\nTiempo de ejecución: {elapsed:.2f} segundos", "INFO")

        # Status final
        self.log("\n" + "=" * 80, "INFO")
        if self.tests_failed == 0:
            self.log("✓ TODOS LOS TESTS DE PERFORMANCE PASARON", "PASS")
        else:
            self.log(f"✗ {self.tests_failed} TESTS FALLIERON - REVISAR ARRIBA", "FAIL")
        self.log("=" * 80, "INFO")


def main():
    """Punto de entrada"""
    runner = PerformanceTestRunner()
    success = runner.run_all_performance_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
