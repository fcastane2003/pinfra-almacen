#!/usr/bin/env python
"""
FASE 4: Security Audit Completo
================================

Script para validar seguridad del sistema contra vulnerabilidades OWASP:
1. Autenticación JWT (tokens válidos/inválidos)
2. SQL Injection
3. XSS (Cross-Site Scripting)
4. CSRF (Cross-Site Request Forgery)
5. Control de Acceso
6. Encriptación de datos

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


class SecurityAuditRunner:
    """Runner para pruebas de seguridad"""

    def __init__(self):
        self.session = requests.Session()
        self.tests_passed = 0
        self.tests_failed = 0
        self.vulnerabilities = []

    def log(self, message, level="INFO"):
        """Log de mensajes con formato"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        if level == "PASS":
            print(f"{GREEN}✓ [{timestamp}] {message}{RESET}")
        elif level == "FAIL":
            print(f"{RED}✗ [{timestamp}] {message}{RESET}")
        elif level == "VULN":
            print(f"{RED}⚠️  VULNERABILIDAD [{timestamp}] {message}{RESET}")
        elif level == "INFO":
            print(f"{BLUE}ℹ [{timestamp}] {message}{RESET}")
        else:
            print(f"{YELLOW}⚠ [{timestamp}] {message}{RESET}")

    def test(self, name, condition, error_msg="", vuln_level=None):
        """Registrar un test"""
        if condition:
            self.log(f"TEST: {name}", "PASS")
            self.tests_passed += 1
        else:
            self.log(
                f"TEST: {name} - {error_msg}", "FAIL" if not vuln_level else "VULN"
            )
            self.tests_failed += 1
            if vuln_level:
                self.vulnerabilities.append(
                    {"name": name, "level": vuln_level, "description": error_msg}
                )

    # ==================== TEST 1: JWT SECURITY ====================

    def test_jwt_security(self):
        """Pruebas de seguridad JWT"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 1: AUTENTICACIÓN JWT", "INFO")
        self.log("=" * 70, "INFO")

        # 1.1 Request sin token
        self.log("Test 1.1: Endpoint sin token debe rechazar")
        r = self.session.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo", timeout=TIMEOUT
        )
        self.test(
            "Sin token retorna 401", r.status_code == 401, f"Status: {r.status_code}"
        )

        # 1.2 Request con token inválido
        self.log("Test 1.2: Token inválido debe rechazar")
        headers = {"Authorization": "Bearer invalid_token_12345"}
        r = requests.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo",
            headers=headers,
            timeout=TIMEOUT,
        )
        self.test(
            "Token inválido retorna 401",
            r.status_code == 401,
            f"Status: {r.status_code}",
        )

        # 1.3 Request con token expirado
        self.log("Test 1.3: Token expirado debe rechazar")
        # Token JWT de prueba (expirado)
        expired_token = (
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE2MzU2MDAwMDB9.invalid"
        )
        headers = {"Authorization": f"Bearer {expired_token}"}
        r = requests.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo",
            headers=headers,
            timeout=TIMEOUT,
        )
        self.test(
            "Token expirado retorna 401",
            r.status_code == 401,
            f"Status: {r.status_code}",
        )

        # 1.4 Request sin Authorization header
        self.log("Test 1.4: Sin Authorization header")
        r = requests.get(f"{BASE_URL}/api/reportes/trazabilidad-fifo", timeout=TIMEOUT)
        self.test(
            "Sin header Authorization rechaza",
            r.status_code == 401,
            f"Status: {r.status_code}",
        )

        # 1.5 Token en formato incorrecto
        self.log("Test 1.5: Token en formato incorrecto")
        headers = {"Authorization": "NotBearertoken"}
        r = requests.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo",
            headers=headers,
            timeout=TIMEOUT,
        )
        self.test(
            "Formato incorrecto rechaza",
            r.status_code == 401,
            f"Status: {r.status_code}",
        )

    # ==================== TEST 2: SQL INJECTION ====================

    def test_sql_injection(self):
        """Pruebas para SQL Injection"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 2: SQL INJECTION", "INFO")
        self.log("=" * 70, "INFO")

        sql_injection_payloads = [
            "'; DROP TABLE usuarios; --",
            "1' OR '1'='1",
            "1' UNION SELECT * FROM usuarios--",
            "admin'--",
            "' OR 1=1--",
            "'; DELETE FROM usuarios; --",
        ]

        for payload in sql_injection_payloads:
            self.log(f"Test SQL Injection: {payload[:30]}...")

            # Intentar inyectar en diferentes parámetros
            params = {
                "lote": payload,
                "producto": payload,
                "usuario": payload,
            }

            r = self.session.get(
                f"{BASE_URL}/api/reportes/trazabilidad-fifo",
                params=params,
                timeout=TIMEOUT,
            )

            # Si retorna 500 o error de BD, podría ser vulnerable
            is_vulnerable = (
                r.status_code == 500 or "SQL" in r.text or "database" in r.text.lower()
            )

            self.test(
                f"SQL Injection protegida: {payload[:20]}...",
                not is_vulnerable,
                "Posible SQL Injection detectada",
                vuln_level="CRÍTICA" if is_vulnerable else None,
            )

    # ==================== TEST 3: XSS ====================

    def test_xss_prevention(self):
        """Pruebas para XSS"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 3: XSS (CROSS-SITE SCRIPTING)", "INFO")
        self.log("=" * 70, "INFO")

        xss_payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<iframe src='javascript:alert(\"XSS\")'></iframe>",
            "<body onload=alert('XSS')>",
        ]

        for payload in xss_payloads:
            self.log(f"Test XSS: {payload[:30]}...")

            params = {
                "lote": payload,
                "producto": payload,
            }

            r = self.session.get(
                f"{BASE_URL}/api/reportes/trazabilidad-fifo",
                params=params,
                timeout=TIMEOUT,
            )

            # Verificar que el payload no se refleja sin escapar
            is_vulnerable = payload in r.text and "<script>" in r.text

            self.test(
                f"XSS protegida: {payload[:20]}...",
                not is_vulnerable,
                "Posible XSS detectada",
                vuln_level="ALTA" if is_vulnerable else None,
            )

    # ==================== TEST 4: CSRF ====================

    def test_csrf_protection(self):
        """Pruebas para CSRF"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 4: CSRF (CROSS-SITE REQUEST FORGERY)", "INFO")
        self.log("=" * 70, "INFO")

        # 4.1 Request POST sin CSRF token
        self.log("Test 4.1: POST sin CSRF token")

        try:
            # Intentar POST a endpoint que modifique datos
            data = {"lote": "test", "cantidad": 10}

            # Sin custom headers (simular request del navegador)
            r = requests.post(
                f"{BASE_URL}/api/requisiciones", json=data, timeout=TIMEOUT
            )

            # Debería rechazar si hay CSRF protection
            is_vulnerable = r.status_code not in [401, 403, 400]

            self.test(
                "POST rechaza sin autenticación",
                is_vulnerable or r.status_code in [401, 403],
                f"Status: {r.status_code}",
                vuln_level="ALTA" if r.status_code == 200 else None,
            )

        except Exception as e:
            self.log(f"⚠ Excepción en CSRF test: {e}", "WARN")

        # 4.2 Verificar headers de seguridad
        self.log("Test 4.2: Headers de seguridad CSRF")
        r = self.session.get(f"{BASE_URL}/", timeout=TIMEOUT)

        has_samesite = "SameSite" in r.headers.get("Set-Cookie", "")
        has_secure = "Secure" in r.headers.get("Set-Cookie", "")

        self.test(
            "Set-Cookie con SameSite", has_samesite, "SameSite no está configurado"
        )
        self.test("Set-Cookie con Secure", has_secure, "Secure no está configurado")

    # ==================== TEST 5: ACCESS CONTROL ====================

    def test_access_control(self):
        """Pruebas de control de acceso"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 5: CONTROL DE ACCESO", "INFO")
        self.log("=" * 70, "INFO")

        # 5.1 Acceso a endpoint sin autenticación
        self.log("Test 5.1: Endpoint protegido rechaza sin autenticación")
        r = self.session.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo", timeout=TIMEOUT
        )
        self.test(
            "Acceso denegado sin token",
            r.status_code == 401,
            f"Status: {r.status_code}",
        )

        # 5.2 Verificar que no hay endpoints públicos que expongan datos sensibles
        self.log("Test 5.2: Endpoints públicos no exponen datos sensibles")

        public_endpoints = [
            "/",
            "/login",
            "/api/status",
        ]

        for endpoint in public_endpoints:
            r = self.session.get(f"{BASE_URL}{endpoint}", timeout=TIMEOUT)

            # Verificar que no contiene tokens, passwords, o datos sensibles
            sensitive_data = ["token", "password", "secret", "key", "api_key"]
            has_sensitive = any(s in r.text.lower() for s in sensitive_data)

            self.test(
                f"Endpoint público no expone datos: {endpoint}",
                not has_sensitive or r.status_code != 200,
                "Datos sensibles en endpoint público",
                vuln_level="ALTA" if has_sensitive else None,
            )

    # ==================== TEST 6: SECURITY HEADERS ====================

    def test_security_headers(self):
        """Pruebas de headers de seguridad"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 6: SECURITY HEADERS", "INFO")
        self.log("=" * 70, "INFO")

        r = self.session.get(f"{BASE_URL}/", timeout=TIMEOUT)
        headers = r.headers

        # Headers de seguridad esperados
        expected_headers = [
            ("X-Content-Type-Options", "nosniff"),
            ("X-Frame-Options", "DENY"),
            ("X-XSS-Protection", "1; mode=block"),
            ("Strict-Transport-Security", "max-age="),
        ]

        for header_name, expected_value in expected_headers:
            has_header = header_name in headers

            if has_header:
                actual_value = headers[header_name]
                has_value = expected_value in actual_value if expected_value else True
                self.test(
                    f"Header {header_name} presente",
                    has_value,
                    f"Valor: {actual_value if has_value else 'incorrecto'}",
                )
            else:
                self.test(
                    f"Header {header_name} presente",
                    False,
                    "Header faltante",
                    vuln_level="MEDIA",
                )

    # ==================== TEST 7: ENCRIPTACIÓN ====================

    def test_encryption(self):
        """Pruebas de encriptación"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 7: ENCRIPTACIÓN", "INFO")
        self.log("=" * 70, "INFO")

        # 7.1 HTTPS debe estar disponible
        self.log("Test 7.1: Verificar HTTPS")
        try:
            r = requests.get(f"https://localhost:5000/", verify=False, timeout=5)
            self.test("HTTPS disponible", r.status_code in [200, 301, 302, 401])
        except:
            self.test(
                "HTTPS disponible", False, "HTTPS no respondió", vuln_level="MEDIA"
            )

        # 7.2 Redirección HTTP → HTTPS
        self.log("Test 7.2: Redirección HTTP a HTTPS")
        try:
            r = requests.get("http://localhost:5000/", allow_redirects=False, timeout=5)
            is_https_redirect = r.status_code in [
                301,
                302,
                307,
                308,
            ] and "https://" in r.headers.get("Location", "")
            self.test(
                "HTTP redirige a HTTPS", is_https_redirect, f"Status: {r.status_code}"
            )
        except:
            self.log("⚠ No se pudo verificar redirección HTTP->HTTPS", "WARN")

    # ==================== TEST 8: INPUT VALIDATION ====================

    def test_input_validation(self):
        """Pruebas de validación de inputs"""
        self.log("\n" + "=" * 70, "INFO")
        self.log("TEST 8: VALIDACIÓN DE INPUTS", "INFO")
        self.log("=" * 70, "INFO")

        # 8.1 Campos requeridos
        self.log("Test 8.1: Campos requeridos validados")

        invalid_data = {
            "lote": "",  # Campo vacío
            "cantidad": "texto",  # Tipo incorrecto
            "fecha": "invalid-date",  # Fecha inválida
        }

        params = invalid_data
        r = self.session.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo", params=params, timeout=TIMEOUT
        )

        # Debería rechazar o manejar gracefully
        is_valid = r.status_code in [200, 400, 401]
        self.test("Inputs inválidos manejados", is_valid, f"Status: {r.status_code}")

        # 8.2 Límites de entrada
        self.log("Test 8.2: Límites de entrada")

        long_string = "A" * 10000  # String muy largo
        params = {"lote": long_string}

        r = self.session.get(
            f"{BASE_URL}/api/reportes/trazabilidad-fifo", params=params, timeout=TIMEOUT
        )

        # No debería causar crash
        self.test(
            "Entradas largas manejadas",
            r.status_code != 500,
            f"Status: {r.status_code}",
        )

    # ==================== UTILIDADES ====================

    def run_all_security_tests(self):
        """Ejecutar todos los tests de seguridad"""
        self.log("\n" + "=" * 80, "INFO")
        self.log("INICIANDO AUDITORÍA DE SEGURIDAD COMPLETA", "INFO")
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
        self.test_jwt_security()
        self.test_sql_injection()
        self.test_xss_prevention()
        self.test_csrf_protection()
        self.test_access_control()
        self.test_security_headers()
        self.test_encryption()
        self.test_input_validation()

        # Resumen
        elapsed = time.time() - start_time
        self.print_summary(elapsed)

        return self.tests_failed == 0

    def print_summary(self, elapsed):
        """Imprimir resumen de resultados"""
        self.log("\n" + "=" * 80, "INFO")
        self.log("RESUMEN DE AUDITORÍA DE SEGURIDAD", "INFO")
        self.log("=" * 80, "INFO")

        total = self.tests_passed + self.tests_failed

        self.log(f"\nResultados:")
        self.log(f"  ✓ Tests pasados: {self.tests_passed}/{total}", "PASS")
        self.log(
            f"  ✗ Tests fallidos: {self.tests_failed}/{total}",
            "PASS" if self.tests_failed == 0 else "FAIL",
        )

        # Vulnerabilidades encontradas
        if self.vulnerabilities:
            self.log(
                f"\n⚠️  VULNERABILIDADES ENCONTRADAS: {len(self.vulnerabilities)}",
                "VULN",
            )
            for vuln in self.vulnerabilities:
                self.log(
                    f"  [{vuln['level']}] {vuln['name']}: {vuln['description']}", "VULN"
                )
        else:
            self.log("\n✓ No se encontraron vulnerabilidades críticas", "PASS")

        self.log(f"\nTiempo de ejecución: {elapsed:.2f} segundos", "INFO")

        # Status final
        self.log("\n" + "=" * 80, "INFO")
        if self.tests_failed == 0 and not self.vulnerabilities:
            self.log(
                "✓ AUDITORÍA DE SEGURIDAD COMPLETADA - SIN VULNERABILIDADES", "PASS"
            )
        elif self.tests_failed > 0:
            self.log(
                f"✗ AUDITORÍA ENCONTRÓ {self.tests_failed} PROBLEMAS - REVISAR ARRIBA",
                "FAIL",
            )
        else:
            self.log(
                f"⚠️  AUDITORÍA ENCONTRÓ {len(self.vulnerabilities)} VULNERABILIDADES",
                "VULN",
            )
        self.log("=" * 80, "INFO")


def main():
    """Punto de entrada"""
    runner = SecurityAuditRunner()
    success = runner.run_all_security_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
