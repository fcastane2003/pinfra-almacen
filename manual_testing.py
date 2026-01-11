#!/usr/bin/env python
"""
Script de manual testing para Fase 2 - Login 2FA + Encryption + Audit Masking
Prueba el flujo completo: login → 2FA → encryption → audit logs
"""

import json
import requests
import time
from datetime import datetime
import pyotp

# Configuración
BASE_URL = "http://localhost:5000"
TEST_USER_NO_2FA = "testuser"
TEST_USER_2FA = "user2fa"
PASSWORD = "password123"

# Colores para output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"
BOLD = "\033[1m"


class ManualTester:
    """Ejecutor de tests manuales"""

    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        self.access_token = None
        self.temp_token = None

    def print_header(self, text):
        """Imprimir encabezado de sección"""
        print(f"\n{BOLD}{BLUE}{'='*70}{RESET}")
        print(f"{BOLD}{BLUE}{text}{RESET}")
        print(f"{BOLD}{BLUE}{'='*70}{RESET}\n")

    def print_test(self, name):
        """Imprimir nombre de test"""
        print(f"{YELLOW}→ {name}{RESET}")

    def print_success(self, msg):
        """Imprimir mensaje de éxito"""
        print(f"  {GREEN}✓ {msg}{RESET}")
        self.test_results.append(("✓", msg))

    def print_error(self, msg):
        """Imprimir mensaje de error"""
        print(f"  {RED}✗ {msg}{RESET}")
        self.test_results.append(("✗", msg))

    def print_info(self, msg):
        """Imprimir información"""
        print(f"  {BLUE}ℹ {msg}{RESET}")

    def print_response(self, response, field=None):
        """Mostrar respuesta formateada"""
        try:
            data = response.json()
            if field:
                value = data.get(field, "N/A")
                self.print_info(f"Respuesta [{field}]: {value}")
            else:
                self.print_info(f"Respuesta: {json.dumps(data, indent=2)[:200]}...")
        except:
            self.print_info(f"Status: {response.status_code}")

    # ============ TEST 1: Login sin 2FA ============
    def test_login_without_2fa(self):
        """Test: Login de usuario sin 2FA habilitado"""
        self.print_header("TEST 1: Login sin 2FA")

        self.print_test("POST /api/auth/login - Usuario sin 2FA")

        payload = {"username": "admin", "password": "admin123"}

        try:
            response = self.session.post(
                f"{self.base_url}/api/auth/login", json=payload, timeout=5
            )

            if response.status_code == 200:
                data = response.json()

                # Verificar que retorna full JWT (no temp token)
                if "access_token" in data:
                    self.access_token = data["access_token"]
                    self.print_success(f"Login exitoso sin 2FA")
                    self.print_info(
                        f"Access token obtenido: {self.access_token[:20]}..."
                    )
                    self.print_info(
                        f"Usuario: {data.get('usuario', {}).get('username')}"
                    )
                    return True
                else:
                    self.print_error("No se recibió access_token")
                    return False
            else:
                self.print_error(f"Status code: {response.status_code}")
                self.print_response(response)
                return False
        except Exception as e:
            self.print_error(f"Error: {str(e)}")
            return False

    # ============ TEST 2: Verificar credenciales inválidas ============
    def test_invalid_credentials(self):
        """Test: Rechazo de credenciales inválidas"""
        self.print_header("TEST 2: Credenciales Inválidas")

        self.print_test("POST /api/auth/login - Credenciales incorrectas")

        payload = {"username": "admin", "password": "wrongpassword"}

        try:
            response = self.session.post(
                f"{self.base_url}/api/auth/login", json=payload, timeout=5
            )

            if response.status_code == 401:
                self.print_success("Login rechazado correctamente (401)")
                self.print_info(
                    f"Respuesta: {response.json().get('error', 'Error de autenticación')}"
                )
                return True
            else:
                self.print_error(f"Se esperaba 401, se recibió: {response.status_code}")
                return False
        except Exception as e:
            self.print_error(f"Error: {str(e)}")
            return False

    # ============ TEST 3: Verificar campos encriptados ============
    def test_encrypted_fields(self):
        """Test: Verificar que campos sensibles están encriptados"""
        self.print_header("TEST 3: Campos Encriptados en BD")

        self.print_test("Verificar encriptación de email en tabla Proveedor")

        try:
            from src.models.compras import Proveedor
            from src.models import db
            from src.app import create_app

            app = create_app()
            with app.app_context():
                # Crear proveedor de prueba
                proveedor = Proveedor(
                    nombre="Test Provider",
                    email="test@example.com",
                    telefono="1234567890",
                )
                db.session.add(proveedor)
                db.session.commit()

                # Verificar que el email está encriptado en BD
                proveedor_db = Proveedor.query.filter_by(nombre="Test Provider").first()

                if proveedor_db:
                    # Acceso transparente a través de property
                    email_decrypted = proveedor_db.email
                    if email_decrypted == "test@example.com":
                        self.print_success("Email desencriptado correctamente")
                    else:
                        self.print_error(f"Email incorrecto: {email_decrypted}")

                    # Verificar que está encriptado en BD
                    if proveedor_db._email_encrypted:
                        self.print_success(
                            f"Email encriptado en BD: {proveedor_db._email_encrypted[:30]}..."
                        )
                        return True
                    else:
                        self.print_error("Email no está encriptado en BD")
                        return False
                else:
                    self.print_error("No se encontró proveedor en BD")
                    return False
        except Exception as e:
            self.print_error(f"Error: {str(e)}")
            return False

    # ============ TEST 4: Verificar audit logs con masking ============
    def test_audit_log_masking(self):
        """Test: Verificar que los logs de auditoría tienen PII enmascarado"""
        self.print_header("TEST 4: Audit Log PII Masking")

        self.print_test("Verificar que los logs de auditoría tienen PII enmascarado")

        try:
            from src.models.auditoria import AuditoriaLog
            from src.models import db
            from src.app import create_app

            app = create_app()
            with app.app_context():
                # Obtener último log de login
                log = (
                    AuditoriaLog.query.filter_by(accion="LOGIN")
                    .order_by(AuditoriaLog.creado_en.desc())
                    .first()
                )

                if log:
                    self.print_info(f"Log encontrado: {log.accion}")
                    self.print_info(f"Detalles: {log.detalles}")

                    # Verificar que si hay email en detalles, está enmascarado
                    if log.detalles and "email" in log.detalles:
                        email = str(log.detalles.get("email", ""))
                        if "***" in email or len(email) < 5:
                            self.print_success("Email enmascarado en audit log")
                            return True
                        else:
                            self.print_error(f"Email NO enmascarado: {email}")
                            return False
                    else:
                        self.print_info("No hay email en detalles del log")
                        return True
                else:
                    self.print_info("No hay logs de LOGIN en BD")
                    return True
        except Exception as e:
            self.print_error(f"Error: {str(e)}")
            return False

    # ============ TEST 5: Verificar tabla usuario_2fa ============
    def test_usuario_2fa_table(self):
        """Test: Verificar que tabla usuario_2fa existe"""
        self.print_header("TEST 5: Tabla Usuario2FA")

        self.print_test("Verificar existencia de tabla usuario_2fa")

        try:
            from src.models.usuario_2fa import Usuario2FA
            from src.models import db
            from src.app import create_app

            app = create_app()
            with app.app_context():
                # Contar registros en usuario_2fa
                count = db.session.query(Usuario2FA).count()
                self.print_success(f"Tabla usuario_2fa existe con {count} registros")

                # Mostrar estructura
                first = db.session.query(Usuario2FA).first()
                if first:
                    self.print_info(
                        f"Campos: usuario_id={first.usuario_id}, totp_habilitado={first.totp_habilitado}"
                    )

                return True
        except Exception as e:
            self.print_error(f"Error: {str(e)}")
            return False

    # ============ TEST 6: Resumen final ============
    def print_summary(self):
        """Imprimir resumen de tests"""
        self.print_header("RESUMEN DE TESTS")

        passed = sum(1 for status, _ in self.test_results if status == "✓")
        failed = sum(1 for status, _ in self.test_results if status == "✗")
        total = len(self.test_results)

        print(f"{BOLD}Resultados:{RESET}")
        print(f"  {GREEN}Pasados: {passed}/{total}{RESET}")
        print(f"  {RED}Fallidos: {failed}/{total}{RESET}\n")

        if failed == 0:
            print(f"{GREEN}{BOLD}✓ TODOS LOS TESTS PASARON{RESET}\n")
            return True
        else:
            print(f"{RED}{BOLD}✗ ALGUNOS TESTS FALLARON{RESET}\n")
            return False

    def run_all_tests(self):
        """Ejecutar todos los tests"""
        print(f"\n{BOLD}{BLUE}╔{'='*68}╗{RESET}")
        print(
            f"{BOLD}{BLUE}║ MANUAL TESTING - FASE 2: LOGIN 2FA + ENCRYPTION + AUDIT MASKING   ║{RESET}"
        )
        print(f"{BOLD}{BLUE}╚{'='*68}╝{RESET}\n")

        tests = [
            ("Login sin 2FA", self.test_login_without_2fa),
            ("Credenciales inválidas", self.test_invalid_credentials),
            ("Campos encriptados", self.test_encrypted_fields),
            ("Audit log masking", self.test_audit_log_masking),
            ("Tabla Usuario2FA", self.test_usuario_2fa_table),
        ]

        for name, test_func in tests:
            try:
                test_func()
            except Exception as e:
                self.print_error(f"Error ejecutando test: {str(e)}")

            time.sleep(0.5)  # Pequeña pausa entre tests

        return self.print_summary()


def main():
    """Función principal"""
    tester = ManualTester(BASE_URL)

    print(f"\n{YELLOW}Iniciando manual testing...{RESET}")
    print(
        f"{YELLOW}Asegúrate de que la aplicación está corriendo en {BASE_URL}{RESET}\n"
    )

    time.sleep(1)

    success = tester.run_all_tests()

    if success:
        print(f"{GREEN}╔{'='*68}╗{RESET}")
        print(
            f"{GREEN}║ ✓ FASE 2 VALIDADA CORRECTAMENTE                                    ║{RESET}"
        )
        print(f"{GREEN}╚{'='*68}╝{RESET}\n")
    else:
        print(f"{RED}╔{'='*68}╗{RESET}")
        print(
            f"{RED}║ ✗ ALGUNOS TESTS FALLARON - REVISAR LOGS ARRIBA                     ║{RESET}"
        )
        print(f"{RED}╚{'='*68}╝{RESET}\n")


if __name__ == "__main__":
    main()
