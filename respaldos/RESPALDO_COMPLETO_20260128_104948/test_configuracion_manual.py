#!/usr/bin/env python3
"""
VALIDACIÓN MANUAL DE MÓDULO DE CONFIGURACIÓN & MANTENIMIENTO
Almacén PINFRA v2.0
Ejecutar: python test_configuracion_manual.py
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Configuración
BASE_URL = "http://127.0.0.1:5000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    ENDC = "\033[0m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"


class ConfiguracionValidator:
    def __init__(self):
        self.token = None
        self.results = {"passed": 0, "failed": 0, "tests": []}

    def print_header(self, text: str):
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*70}")
        print(f"  {text}")
        print(f"{'='*70}{Colors.ENDC}\n")

    def print_section(self, text: str):
        print(f"{Colors.CYAN}{Colors.BOLD}▶ {text}{Colors.ENDC}")

    def print_success(self, text: str):
        print(f"{Colors.GREEN}✅ {text}{Colors.ENDC}")

    def print_error(self, text: str):
        print(f"{Colors.RED}❌ {text}{Colors.ENDC}")

    def print_warning(self, text: str):
        print(f"{Colors.YELLOW}⚠️  {text}{Colors.ENDC}")

    def print_info(self, text: str):
        print(f"{Colors.BLUE}ℹ️  {text}{Colors.ENDC}")

    def log_test(self, name: str, passed: bool, details: str = ""):
        """Registrar resultado de prueba"""
        if passed:
            self.results["passed"] += 1
            status = "PASSED"
        else:
            self.results["failed"] += 1
            status = "FAILED"

        self.results["tests"].append(
            {
                "name": name,
                "status": status,
                "details": details,
                "timestamp": datetime.now().isoformat(),
            }
        )

    def get_token(self, email: str, password: str) -> Optional[str]:
        """Obtener token JWT"""
        self.print_section("Obtener Token de Autenticación")

        try:
            response = requests.post(
                f"{BASE_URL}/api/auth/login",
                json={"email": email, "password": password},
                timeout=5,
            )

            if response.status_code == 200:
                data = response.json()
                token = data.get("access_token")
                self.print_success(f"Token obtenido para {email}")
                self.print_info(f"Token: {token[:20]}...")
                return token
            else:
                self.print_error(
                    f"Fallo autenticación (Status: {response.status_code})"
                )
                self.print_info(f"Response: {response.text[:200]}")
                return None

        except requests.exceptions.ConnectionError:
            self.print_error(f"No se pudo conectar a {BASE_URL}")
            self.print_warning(
                "Asegúrate de que el servidor está corriendo: python app.py"
            )
            return None
        except Exception as e:
            self.print_error(f"Error al obtener token: {str(e)}")
            return None

    def make_request(
        self, method: str, endpoint: str, data: Dict = None, expected_status: int = 200
    ) -> Optional[Dict]:
        """Hacer request HTTP con validación"""

        headers = {}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        url = f"{BASE_URL}{endpoint}"

        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == "PUT":
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == "DELETE":
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                return None

            if response.status_code == expected_status:
                try:
                    return response.json()
                except:
                    return {"status": "ok", "content": response.text[:100]}
            else:
                self.print_warning(
                    f"Status inesperado: {response.status_code} (esperado: {expected_status})"
                )
                return None

        except Exception as e:
            self.print_error(f"Request error: {str(e)}")
            return None

    def test_info_sistema(self):
        """TEST 1: Información del Sistema"""
        self.print_section("TEST 1: Información del Sistema")

        response = self.make_request("GET", "/api/configuracion/info-sistema")

        if response:
            required_fields = ["nombre_empresa", "version", "ambiente", "base_datos"]
            has_all = all(field in response for field in required_fields)

            if has_all:
                self.print_success("Información del sistema obtenida correctamente")
                self.print_info(f"Empresa: {response.get('nombre_empresa')}")
                self.print_info(f"Versión: {response.get('version')}")
                self.print_info(f"Ambiente: {response.get('ambiente')}")
                self.print_info(f"BD: {response.get('base_datos')}")
                self.log_test("info_sistema", True, f"Respuesta: {response}")
                return True
            else:
                self.print_error("Campos faltantes en respuesta")
                self.log_test("info_sistema", False, f"Campos faltantes")
                return False
        else:
            self.print_error("No se obtuvo respuesta")
            self.log_test("info_sistema", False, "Sin respuesta del servidor")
            return False

    def test_configuraciones(self):
        """TEST 2: Obtener Configuraciones"""
        self.print_section("TEST 2: Obtener Configuraciones")

        response = self.make_request("GET", "/api/configuracion/configuraciones")

        if response is not None:
            self.print_success("Configuraciones obtenidas")
            if isinstance(response, dict):
                self.print_info(f"Total de configuraciones: {len(response)}")
                if response:
                    for key in list(response.keys())[:3]:
                        self.print_info(f"  - {key}: {response[key]}")
            self.log_test("configuraciones", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se obtuvieron configuraciones")
            self.log_test("configuraciones", False, "Sin respuesta")
            return False

    def test_cache_management(self):
        """TEST 3: Gestión de Caché"""
        self.print_section("TEST 3: Gestión de Caché")

        response = self.make_request("DELETE", "/api/configuracion/cache")

        if response:
            self.print_success("Caché limpiado correctamente")
            self.print_info(f"Timestamp: {response.get('timestamp', 'N/A')}")
            self.log_test("cache_management", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se pudo limpiar caché")
            self.log_test("cache_management", False, "Error limpiando caché")
            return False

    def test_database_optimization(self):
        """TEST 4: Optimización de Base de Datos"""
        self.print_section("TEST 4: Optimización de Base de Datos")

        response = self.make_request("POST", "/api/configuracion/optimizar")

        if response:
            self.print_success("Base de datos optimizada")
            self.print_info(f"Mensaje: {response.get('mensaje', 'N/A')}")
            self.log_test("db_optimization", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se pudo optimizar BD")
            self.log_test("db_optimization", False, "Error optimizando BD")
            return False

    def test_indices_regeneration(self):
        """TEST 5: Regeneración de Índices"""
        self.print_section("TEST 5: Regeneración de Índices")

        response = self.make_request("POST", "/api/configuracion/indices")

        if response:
            self.print_success("Índices regenerados")
            if "indices_procesados" in response:
                self.print_info(f"Índices procesados: {response['indices_procesados']}")
            self.log_test("indices_regeneration", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se pudieron regenerar índices")
            self.log_test("indices_regeneration", False, "Error regenerando índices")
            return False

    def test_activity_logs(self):
        """TEST 6: Registro de Actividades"""
        self.print_section("TEST 6: Registro de Actividades")

        response = self.make_request("GET", "/api/configuracion/logs?page=1&per_page=5")

        if response:
            self.print_success("Logs de actividad obtenidos")
            if isinstance(response, dict):
                self.print_info(f"Total registros: {response.get('total', 0)}")
                self.print_info(f"Páginas: {response.get('pages', 0)}")
                data = response.get("data", [])
                if data:
                    self.print_info(f"Primeros registros: {len(data)}")
            self.log_test("activity_logs", True, f"Respuesta parcial obtenida")
            return True
        else:
            self.print_error("No se obtuvieron logs")
            self.log_test("activity_logs", False, "Error obteniendo logs")
            return False

    def test_backup_creation(self):
        """TEST 7: Crear Respaldo"""
        self.print_section("TEST 7: Crear Respaldo en Servidor")

        response = self.make_request("POST", "/api/configuracion/respaldar")

        if response:
            self.print_success("Respaldo creado en servidor")
            if "ruta" in response:
                self.print_info(f"Ubicación: {response['ruta']}")
            if "tamaño" in response:
                self.print_info(f"Tamaño: {response['tamaño']} bytes")
            self.log_test("backup_creation", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se pudo crear respaldo")
            self.log_test("backup_creation", False, "Error creando respaldo")
            return False

    def test_auditoria_resumen(self):
        """TEST 8: Resumen de Auditoría"""
        self.print_section("TEST 8: Resumen de Auditoría")

        response = self.make_request("GET", "/api/configuracion/auditoria/resumen")

        if response:
            self.print_success("Resumen de auditoría obtenido")
            self.print_info(f"Total logs: {response.get('total_logs', 0)}")
            errors = response.get("errores", 0)
            if errors > 0:
                self.print_warning(f"Errores registrados: {errors}")
            else:
                self.print_success(f"Sin errores")
            self.log_test("auditoria_resumen", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se obtuvo resumen")
            self.log_test("auditoria_resumen", False, "Error obteniendo resumen")
            return False

    def test_auditoria_logs(self):
        """TEST 9: Logs de Auditoría Detallados"""
        self.print_section("TEST 9: Logs de Auditoría Detallados")

        response = self.make_request(
            "GET", "/api/configuracion/auditoria/logs?page=1&per_page=3"
        )

        if response:
            self.print_success("Logs detallados de auditoría obtenidos")
            if isinstance(response, dict):
                data = response.get("data", [])
                self.print_info(f"Registros obtenidos: {len(data)}")
                if data:
                    first = data[0]
                    self.print_info(
                        f"Primero: {first.get('accion', 'N/A')} - {first.get('resultado', 'N/A')}"
                    )
            self.log_test("auditoria_logs", True, "Logs obtenidos")
            return True
        else:
            self.print_error("No se obtuvieron logs detallados")
            self.log_test("auditoria_logs", False, "Error obteniendo logs")
            return False

    def test_integraciones(self):
        """TEST 10: Estado de Integraciones"""
        self.print_section("TEST 10: Estado de Integraciones")

        response = self.make_request("GET", "/api/configuracion/integraciones")

        if response:
            self.print_success("Estado de integraciones obtenido")
            if isinstance(response, list):
                self.print_info(f"Total integraciones: {len(response)}")
                for integracion in response[:3]:
                    nombre = integracion.get("nombre", "N/A")
                    estado = integracion.get("estado", "N/A")
                    status = "✅" if estado == "activo" else "❌"
                    self.print_info(f"  {status} {nombre}: {estado}")
            self.log_test("integraciones", True, f"Respuesta: {response}")
            return True
        else:
            self.print_error("No se obtuvo estado de integraciones")
            self.log_test("integraciones", False, "Error obteniendo integraciones")
            return False

    def run_all_tests(self):
        """Ejecutar todas las pruebas"""

        self.print_header("VALIDACIÓN COMPLETA - MÓDULO CONFIGURACIÓN & MANTENIMIENTO")
        self.print_info(f"Fecha: {datetime.now().isoformat()}")
        self.print_info(f"Servidor: {BASE_URL}")

        # Obtener token primero
        self.token = self.get_token(ADMIN_EMAIL, ADMIN_PASSWORD)

        if not self.token:
            self.print_error("No se pudo obtener token de autenticación")
            self.print_warning("Asegúrate de:")
            self.print_warning("  1. El servidor está corriendo: python app.py")
            self.print_warning("  2. La base de datos está inicializada")
            self.print_warning("  3. Las credenciales son correctas")
            return False

        # Ejecutar pruebas
        time.sleep(1)

        tests = [
            self.test_info_sistema,
            self.test_configuraciones,
            self.test_cache_management,
            self.test_database_optimization,
            self.test_indices_regeneration,
            self.test_activity_logs,
            self.test_backup_creation,
            self.test_auditoria_resumen,
            self.test_auditoria_logs,
            self.test_integraciones,
        ]

        for test_func in tests:
            try:
                test_func()
                time.sleep(0.5)  # Esperar entre pruebas
            except Exception as e:
                self.print_error(f"Error en {test_func.__name__}: {str(e)}")
                self.log_test(test_func.__name__, False, str(e))

        # Mostrar resumen
        self.print_summary()

        return self.results["failed"] == 0

    def print_summary(self):
        """Mostrar resumen de resultados"""

        self.print_header("RESUMEN DE RESULTADOS")

        total = self.results["passed"] + self.results["failed"]
        percentage = (self.results["passed"] / total * 100) if total > 0 else 0

        self.print_info(f"Total de pruebas: {total}")
        self.print_success(f"Pruebas exitosas: {self.results['passed']}")
        if self.results["failed"] > 0:
            self.print_error(f"Pruebas fallidas: {self.results['failed']}")

        self.print_info(f"Porcentaje de éxito: {percentage:.1f}%")

        # Mostrar detalles
        print(f"\n{Colors.BOLD}Detalles de pruebas:{Colors.ENDC}")
        for test in self.results["tests"]:
            status = "✅" if test["status"] == "PASSED" else "❌"
            print(f"  {status} {test['name']}: {test['status']}")

        # Recomendación final
        print(f"\n{Colors.BOLD}Conclusión:{Colors.ENDC}")
        if self.results["failed"] == 0:
            self.print_success("Todas las pruebas pasaron exitosamente! ✨")
            self.print_success(
                "El módulo de Configuración & Mantenimiento está completamente operacional."
            )
        else:
            self.print_warning(f"Hay {self.results['failed']} prueba(s) que fallaron.")
            self.print_warning("Revisa los errores arriba para más detalles.")


def main():
    """Función principal"""
    validator = ConfiguracionValidator()
    success = validator.run_all_tests()

    # Guardar resultados en archivo
    with open("test_results.json", "w") as f:
        json.dump(validator.results, f, indent=2)
    print(f"\n{Colors.BLUE}Resultados guardados en: test_results.json{Colors.ENDC}\n")

    return 0 if success else 1


if __name__ == "__main__":
    exit(main())
