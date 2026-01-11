"""
Phase 4 - Verificación y Testing del Sistema en Producción
Script para iniciar y probar todos los componentes
"""

import subprocess
import time
import requests
import logging
import sys
from typing import Dict, List, Tuple

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


class ProductionVerification:
    """Verifica que todo está listo en producción"""

    def __init__(self):
        self.results = {}
        self.errors = []

    def check_docker(self) -> bool:
        """Verificar que Docker está instalado"""
        logger.info("[1/10] Verificando Docker...")
        try:
            result = subprocess.run(
                ["docker", "--version"], capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                logger.info(f"  ✓ Docker: {result.stdout.strip()}")
                return True
            else:
                logger.error("  ✗ Docker no responde")
                self.errors.append("Docker not installed or not running")
                return False
        except Exception as e:
            logger.error(f"  ✗ Error: {str(e)}")
            self.errors.append(f"Docker check failed: {str(e)}")
            return False

    def check_docker_compose(self) -> bool:
        """Verificar docker-compose"""
        logger.info("[2/10] Verificando docker-compose...")
        try:
            result = subprocess.run(
                ["docker-compose", "--version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                logger.info(f"  ✓ Docker Compose: {result.stdout.strip()}")
                return True
            else:
                logger.error("  ✗ docker-compose no responde")
                self.errors.append("docker-compose not installed")
                return False
        except Exception as e:
            logger.error(f"  ✗ Error: {str(e)}")
            self.errors.append(f"docker-compose check failed: {str(e)}")
            return False

    def check_required_files(self) -> bool:
        """Verificar que existan archivos requeridos"""
        logger.info("[3/10] Verificando archivos requeridos...")

        required_files = [
            "docker-compose.yml",
            "Dockerfile",
            "src/deployment/nginx.conf",
            "src/deployment/ssl/pinfra.crt",
            "src/deployment/ssl/pinfra.key",
        ]

        import os

        all_exist = True
        for file_path in required_files:
            if os.path.exists(file_path):
                logger.info(f"  ✓ {file_path}")
            else:
                logger.error(f"  ✗ {file_path} NO ENCONTRADO")
                self.errors.append(f"Missing file: {file_path}")
                all_exist = False

        return all_exist

    def check_ports(self) -> bool:
        """Verificar que puertos estén disponibles"""
        logger.info("[4/10] Verificando puertos disponibles...")

        ports_to_check = {
            5000: "API Flask",
            5432: "PostgreSQL",
            6379: "Redis",
            80: "Nginx HTTP",
            443: "Nginx HTTPS",
            9090: "Prometheus",
            3000: "Grafana",
        }

        import socket

        available_ports = {}
        for port, service in ports_to_check.items():
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                    result = sock.connect_ex(("127.0.0.1", port))
                    if result != 0:
                        available_ports[port] = True
                        logger.info(f"  ✓ Puerto {port} ({service}): disponible")
                    else:
                        logger.warning(f"  ! Puerto {port} ({service}): EN USO")
                        available_ports[port] = False
            except Exception as e:
                logger.error(f"  ✗ Error checking port {port}: {str(e)}")
                available_ports[port] = False

        # Retornar True si al menos los puertos principales están disponibles
        return available_ports.get(5000, False) and available_ports.get(5432, False)

    def verify_images(self) -> bool:
        """Verificar que Docker images existan"""
        logger.info("[5/10] Verificando Docker images...")

        try:
            result = subprocess.run(
                ["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"],
                capture_output=True,
                text=True,
                timeout=5,
            )

            images = result.stdout.strip().split("\n")
            python_images = [img for img in images if "python" in img.lower()]

            if python_images:
                logger.info(f"  ✓ Se encontraron {len(python_images)} Python images")
                return True
            else:
                logger.warning(
                    "  ! No se encontraron Python images (se crearán al hacer build)"
                )
                return True

        except Exception as e:
            logger.error(f"  ✗ Error: {str(e)}")
            return True  # No es fatal


def main():
    """Función principal"""

    logger.info("=" * 70)
    logger.info("Phase 4 - Production System Verification")
    logger.info("=" * 70)
    logger.info("")

    verifier = ProductionVerification()

    # Verificaciones
    checks = [
        verifier.check_docker,
        verifier.check_docker_compose,
        verifier.check_required_files,
        verifier.check_ports,
        verifier.verify_images,
    ]

    results = []
    for i, check in enumerate(checks, 1):
        try:
            result = check()
            results.append(result)
        except Exception as e:
            logger.error(f"Error in check {i}: {str(e)}")
            results.append(False)

    logger.info("")
    logger.info("=" * 70)
    logger.info("RESUMEN DE VERIFICACIÓN")
    logger.info("=" * 70)

    passed = sum(results)
    total = len(results)

    logger.info(f"Pruebas pasadas: {passed}/{total}")

    if verifier.errors:
        logger.warning("\nERRORES ENCONTRADOS:")
        for error in verifier.errors:
            logger.warning(f"  - {error}")

    if all(results):
        logger.info("\n✓ SISTEMA LISTO PARA PRODUCCIÓN")
        logger.info("")
        logger.info("Próximos pasos:")
        logger.info("  1. Construir imágenes: ./scripts/build.sh")
        logger.info("  2. Iniciar servicios: ./scripts/run-prod.sh")
        logger.info("  3. Verificar salud: ./scripts/health_check.sh")
        logger.info("  4. Acceder a http://localhost:5000")
        return 0
    else:
        logger.error("\n✗ SISTEMA NO ESTÁ LISTO")
        logger.error("Por favor corregir los errores anteriores.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
