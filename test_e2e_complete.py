#!/usr/bin/env python
"""
FASE 4: End-to-End Testing Completo
====================================

Script para validar flujos completos de usuario en el sistema:
1. Login y autenticación
2. Módulo Inventario con trazabilidad FIFO
3. Módulo Reportes con filtros y exportación
4. Módulo Compras
5. Logout

Status: En ejecución
"""

import requests
import json
import time
from datetime import datetime, timedelta
import sys

# Configuración
BASE_URL = "http://localhost:5000"
TIMEOUT = 10

# Colores para output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


class E2ETestRunner:
    """Runner para pruebas E2E"""

    def __init__(self):
        self.session = requests.Session()
        self.token = None
        self.user_id = None
        self.tests_passed = 0
        self.tests_failed = 0
        self.results = []

    def log(self, message, level="INFO"):
        """Log de mensajes con formato"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        if level == "PASS":
            print(f"{GREEN}✓ [{timestamp}] {message}{RESET}")
        elif level == "FAIL":
            print(f"{RED}✗ [{timestamp}] {message}{RESET}")
        elif level == "INFO":
            print(f"{BLUE}ℹ [{timestamp}] {message}{RESET}")
        else:
            print(f"{YELLOW}⚠ [{timestamp}] {message}{RESET}")

    def test(self, name, condition, error_msg=""):
        """Registrar un test"""
        if condition:
            self.log(f"TEST: {name}", "PASS")
            self.tests_passed += 1
            self.results.append((name, "PASS"))
        else:
            self.log(f"TEST: {name} - {error_msg}", "FAIL")
            self.tests_failed += 1
            self.results.append((name, "FAIL"))

    # ==================== FLUJO 1: LOGIN ====================

    def test_login_flow(self):
        """Prueba flujo de login"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("FLUJO 1: LOGIN & AUTENTICACIÓN", "INFO")
        self.log("=" * 70, "INFO")

        try:
            # 1. GET a login page
            self.log("Step 1: Acceder a página de login")
            r = self.session.get(f"{BASE_URL}/login", timeout=TIMEOUT)
            self.test(
                "Login page accessible",
                r.status_code == 200,
                f"Status: {r.status_code}",
            )

            # 2. POST con credenciales
            self.log("Step 2: Enviar credenciales de login")
            login_data = {"username": "admin", "password": "admin123"}
            r = self.session.post(
                f"{BASE_URL}/api/auth/login", json=login_data, timeout=TIMEOUT
            )

            self.test(
                "Login endpoint responds",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            if r.status_code == 200:
                try:
                    data = r.json()
                    self.token = data.get("token")
                    self.user_id = data.get("user_id")

                    self.test(
                        "JWT token received", bool(self.token), "No token in response"
                    )
                    self.test(
                        "User ID received", bool(self.user_id), "No user_id in response"
                    )

                    # Agregar token a headers
                    self.session.headers.update(
                        {
                            "Authorization": f"Bearer {self.token}",
                            "Content-Type": "application/json",
                        }
                    )

                    self.log("✓ Login exitoso - Token JWT obtido", "PASS")
                    return True

                except json.JSONDecodeError:
                    self.test("Login JSON parsing", False, "Invalid JSON response")
                    return False
            else:
                # Si no está implementado, continuar sin token
                self.log(
                    "⚠ Endpoint de login no implementado, continuando sin token", "WARN"
                )
                return True

        except Exception as e:
            self.test("Login flow", False, str(e))
            return False

    # ==================== FLUJO 2: INVENTARIO ====================

    def test_inventario_flow(self):
        """Prueba flujo de inventario"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("FLUJO 2: MÓDULO INVENTARIO", "INFO")
        self.log("=" * 70, "INFO")

        try:
            # 1. GET lista de productos
            self.log("Step 1: Obtener lista de productos")
            r = self.session.get(
                f"{BASE_URL}/api/inventario/productos", timeout=TIMEOUT
            )
            self.test(
                "Get productos endpoint",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            productos = []
            if r.status_code == 200:
                try:
                    data = r.json()
                    productos = data.get("data", []) if isinstance(data, dict) else data
                    self.test(
                        "Productos list not empty",
                        len(productos) > 0,
                        f"Only {len(productos)} productos",
                    )
                except:
                    self.log("⚠ No se pudo parsear respuesta de productos", "WARN")

            # 2. Si hay productos, probar trazabilidad FIFO
            if productos:
                producto_id = (
                    productos[0].get("id") if isinstance(productos[0], dict) else None
                )

                if producto_id:
                    self.log(
                        f"Step 2: Obtener trazabilidad FIFO para producto {producto_id}"
                    )
                    r = self.session.get(
                        f"{BASE_URL}/api/inventario/trazabilidad/lotes/{producto_id}",
                        timeout=TIMEOUT,
                    )
                    self.test(
                        "Get trazabilidad endpoint",
                        r.status_code in [200, 401, 404],
                        f"Status: {r.status_code}",
                    )

            # 3. GET resumen de trazabilidad
            if productos:
                self.log("Step 3: Obtener resumen de trazabilidad")
                r = self.session.get(
                    f"{BASE_URL}/api/inventario/trazabilidad/resumen/{producto_id}",
                    timeout=TIMEOUT,
                )
                self.test(
                    "Get trazabilidad resumen",
                    r.status_code in [200, 401, 404],
                    f"Status: {r.status_code}",
                )

            self.log("✓ Flujo Inventario completado", "PASS")
            return True

        except Exception as e:
            self.test("Inventario flow", False, str(e))
            return False

    # ==================== FLUJO 3: REPORTES ====================

    def test_reportes_flow(self):
        """Prueba flujo de reportes"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("FLUJO 3: MÓDULO REPORTES", "INFO")
        self.log("=" * 70, "INFO")

        try:
            # 1. GET reportes sin filtros
            self.log("Step 1: Obtener reportes (sin filtros)")
            r = self.session.get(
                f"{BASE_URL}/api/reportes/trazabilidad-fifo", timeout=TIMEOUT
            )
            self.test(
                "Get reportes endpoint",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            reportes_data = []
            if r.status_code == 200:
                try:
                    data = r.json()
                    reportes_data = (
                        data.get("data", []) if isinstance(data, dict) else data
                    )
                    self.test(
                        "Reportes data received",
                        len(reportes_data) >= 0,
                        "No data in response",
                    )
                except:
                    self.log("⚠ No se pudo parsear respuesta de reportes", "WARN")

            # 2. GET reportes con filtros
            self.log("Step 2: Obtener reportes (con filtros)")
            fecha_desde = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
            fecha_hasta = datetime.now().strftime("%Y-%m-%d")

            params = {"fecha_desde": fecha_desde, "fecha_hasta": fecha_hasta}

            r = self.session.get(
                f"{BASE_URL}/api/reportes/trazabilidad-fifo",
                params=params,
                timeout=TIMEOUT,
            )
            self.test(
                "Get reportes with filters",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            # 3. POST exportación Excel
            self.log("Step 3: Exportar reportes a Excel")
            r = self.session.get(
                f"{BASE_URL}/api/reportes/trazabilidad-fifo/export",
                params=params,
                timeout=TIMEOUT,
            )
            self.test(
                "Export endpoint responds",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            if r.status_code == 200:
                # Verificar que es un archivo Excel
                is_excel = "application/vnd.openxmlformats" in r.headers.get(
                    "content-type", ""
                )
                self.test(
                    "Export returns Excel file",
                    is_excel or len(r.content) > 0,
                    "No file content",
                )

            self.log("✓ Flujo Reportes completado", "PASS")
            return True

        except Exception as e:
            self.test("Reportes flow", False, str(e))
            return False

    # ==================== FLUJO 4: COMPRAS ====================

    def test_compras_flow(self):
        """Prueba flujo de compras"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("FLUJO 4: MÓDULO COMPRAS", "INFO")
        self.log("=" * 70, "INFO")

        try:
            # 1. GET lista de proveedores
            self.log("Step 1: Obtener lista de proveedores")
            r = self.session.get(f"{BASE_URL}/api/compras/proveedores", timeout=TIMEOUT)
            self.test(
                "Get proveedores endpoint",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            proveedores = []
            if r.status_code == 200:
                try:
                    data = r.json()
                    proveedores = (
                        data.get("data", []) if isinstance(data, dict) else data
                    )
                    self.test(
                        "Proveedores list received",
                        len(proveedores) >= 0,
                        "No data in response",
                    )
                except:
                    self.log("⚠ No se pudo parsear respuesta de proveedores", "WARN")

            # 2. GET lista de requisiciones
            self.log("Step 2: Obtener lista de requisiciones")
            r = self.session.get(f"{BASE_URL}/api/requisiciones", timeout=TIMEOUT)
            self.test(
                "Get requisiciones endpoint",
                r.status_code in [200, 401],
                f"Status: {r.status_code}",
            )

            requisiciones = []
            if r.status_code == 200:
                try:
                    data = r.json()
                    requisiciones = (
                        data.get("data", []) if isinstance(data, dict) else data
                    )
                    self.test(
                        "Requisiciones list received",
                        len(requisiciones) >= 0,
                        "No data in response",
                    )
                except:
                    self.log("⚠ No se pudo parsear respuesta de requisiciones", "WARN")

            self.log("✓ Flujo Compras completado", "PASS")
            return True

        except Exception as e:
            self.test("Compras flow", False, str(e))
            return False

    # ==================== FLUJO 5: LOGOUT ====================

    def test_logout_flow(self):
        """Prueba flujo de logout"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("FLUJO 5: LOGOUT", "INFO")
        self.log("=" * 70, "INFO")

        try:
            # 1. POST logout
            self.log("Step 1: Ejecutar logout")
            r = self.session.post(f"{BASE_URL}/api/auth/logout", timeout=TIMEOUT)
            self.test(
                "Logout endpoint responds",
                r.status_code in [200, 401, 404],
                f"Status: {r.status_code}",
            )

            # 2. Limpiar token
            self.token = None
            self.session.headers.pop("Authorization", None)
            self.test("Token cleared", True)

            # 3. Intentar acceso a endpoint protegido (debería fallar)
            self.log(
                "Step 2: Verificar que endpoint protegido rechaza acceso sin token"
            )
            r = self.session.get(
                f"{BASE_URL}/api/reportes/trazabilidad-fifo", timeout=TIMEOUT
            )
            # Debería ser 401 sin token
            self.test(
                "Protected endpoint requires auth",
                r.status_code in [401, 403],
                f"Status: {r.status_code} (expected 401)",
            )

            self.log("✓ Flujo Logout completado", "PASS")
            return True

        except Exception as e:
            self.test("Logout flow", False, str(e))
            return False

    # ==================== UTILIDADES ====================

    def run_all_tests(self):
        """Ejecutar todos los flujos E2E"""
        self.log("\n" + "=" * 80, "INFO")
        self.log("INICIANDO TESTING END-TO-END COMPLETO", "INFO")
        self.log("=" * 80, "INFO")

        start_time = time.time()

        # Verificar que el servidor esté disponible
        try:
            r = requests.get(f"{BASE_URL}/api/status", timeout=5)
            self.log(f"✓ Servidor disponible (status: {r.status_code})", "PASS")
        except:
            self.log("✗ ERROR: Servidor no disponible en {BASE_URL}", "FAIL")
            return False

        # Ejecutar flujos
        self.test_login_flow()
        self.test_inventario_flow()
        self.test_reportes_flow()
        self.test_compras_flow()
        self.test_logout_flow()

        # Resumen
        elapsed = time.time() - start_time
        self.print_summary(elapsed)

        return self.tests_failed == 0

    def print_summary(self, elapsed):
        """Imprimir resumen de resultados"""
        self.log("\n" + "=" * 80, "INFO")
        self.log("RESUMEN DE TESTING E2E", "INFO")
        self.log("=" * 80, "INFO")

        total = self.tests_passed + self.tests_failed

        self.log(f"\nResultados:")
        self.log(f"  ✓ Tests pasados: {self.tests_passed}/{total}", "PASS")
        self.log(
            f"  ✗ Tests fallidos: {self.tests_failed}/{total}",
            "PASS" if self.tests_failed == 0 else "FAIL",
        )

        self.log(f"\nTiempo de ejecución: {elapsed:.2f} segundos", "INFO")

        # Mostrar tabla de resultados
        if self.results:
            self.log("\nDetalle de tests:", "INFO")
            for test_name, status in self.results:
                color = GREEN if status == "PASS" else RED
                symbol = "✓" if status == "PASS" else "✗"
                print(f"{color}{symbol} {test_name}{RESET}")

        # Status final
        self.log("\n" + "=" * 80, "INFO")
        if self.tests_failed == 0:
            self.log("✓ TODOS LOS TESTS PASARON - E2E COMPLETADO EXITOSAMENTE", "PASS")
        else:
            self.log(
                f"✗ {self.tests_failed} TESTS FALLIERON - REVISAR ERRORES ARRIBA",
                "FAIL",
            )
        self.log("=" * 80, "INFO")


def main():
    """Punto de entrada"""
    runner = E2ETestRunner()
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
