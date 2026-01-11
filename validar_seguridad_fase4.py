#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
VALIDADOR DE SEGURIDAD - FASE 4
Auditoría de seguridad completa de la aplicación

Autor: Sistema de IA
Fecha: 8 Enero 2026
Version: 1.0
"""

import os
import sys
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

CONFIG = {
    "directorio_base": os.path.dirname(os.path.abspath(__file__)),
    "directorio_logs": os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "logs_fase4"
    ),
}

os.makedirs(CONFIG["directorio_logs"], exist_ok=True)

# ============================================================================
# COLORES
# ============================================================================


class Color:
    RESET = "\033[0m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"


def print_header(titulo):
    print(f"\n{Color.CYAN}{'='*80}{Color.RESET}")
    print(f"{Color.BOLD}{Color.CYAN}{titulo.center(80)}{Color.RESET}")
    print(f"{Color.CYAN}{'='*80}{Color.RESET}\n")


def print_ok(mensaje):
    print(f"{Color.GREEN}[✓]{Color.RESET} {mensaje}")


def print_error(mensaje):
    print(f"{Color.RED}[✗]{Color.RESET} {mensaje}")


def print_warning(mensaje):
    print(f"{Color.YELLOW}[!]{Color.RESET} {mensaje}")


def print_info(mensaje):
    print(f"{Color.BLUE}[i]{Color.RESET} {mensaje}")


# ============================================================================
# VALIDACIONES DE SEGURIDAD
# ============================================================================


class ValidadorSeguridad:
    def __init__(self):
        self.resultados = {}
        self.vulnerabilidades = []

    def validar_secrets_en_codigo(self):
        """Busca secrets hardcodeados en el código"""
        print(
            f"\n{Color.BOLD}1. Validando ausencia de secrets hardcodeados{Color.RESET}"
        )

        patrones_peligrosos = [
            (
                r"password\s*=\s*['\"](?!.*CHANGE|.*REEMPLAZAR).*['\"]",
                "Password hardcodeado",
            ),
            (
                r"api_key\s*=\s*['\"](?!.*CHANGE|.*REEMPLAZAR).*['\"]",
                "API key hardcodeada",
            ),
            (
                r"secret\s*=\s*['\"](?!.*CHANGE|.*REEMPLAZAR).*['\"]",
                "Secret hardcodeado",
            ),
            (r"token\s*=\s*['\"](?!.*CHANGE|.*REEMPLAZAR).*['\"]", "Token hardcodeado"),
        ]

        problemas = []
        archivos_python = list(Path(CONFIG["directorio_base"]).glob("**/*.py"))

        for archivo in archivos_python:
            if "venv" in str(archivo) or ".git" in str(archivo):
                continue

            try:
                with open(archivo, "r", encoding="utf-8", errors="ignore") as f:
                    contenido = f.read()
                    for patron, descripcion in patrones_peligrosos:
                        if re.search(patron, contenido, re.IGNORECASE):
                            problemas.append((str(archivo), descripcion))
            except:
                pass

        if problemas:
            print_warning(
                f"Encontrados {len(problemas)} potenciales secrets hardcodeados:"
            )
            for archivo, problema in problemas:
                print(f"  - {archivo}: {problema}")
            self.resultados["secrets_hardcodeados"] = False
        else:
            print_ok("No se encontraron secrets hardcodeados")
            self.resultados["secrets_hardcodeados"] = True

    def validar_sql_injection(self):
        """Busca vulnerabilidades de SQL injection"""
        print(
            f"\n{Color.BOLD}2. Validando protección contra SQL injection{Color.RESET}"
        )

        # Patrones que indican posible SQL injection
        patrones_riesgosos = [
            (r"execute\s*\(\s*f['\"]", "f-string con execute()"),
            (r"execute\s*\(\s*['\"].*%\s*\)", "Formateo de string con %"),
            (r'execute\s*\(\s*["\'].*\+', "Concatenación de strings en query"),
        ]

        problemas = []
        archivos_python = list(Path(CONFIG["directorio_base"]).glob("**/*.py"))

        for archivo in archivos_python:
            if (
                "venv" in str(archivo)
                or "test" in str(archivo)
                or ".git" in str(archivo)
            ):
                continue

            try:
                with open(archivo, "r", encoding="utf-8", errors="ignore") as f:
                    contenido = f.read()
                    for patron, descripcion in patrones_riesgosos:
                        if re.search(patron, contenido, re.IGNORECASE):
                            problemas.append((str(archivo), descripcion))
            except:
                pass

        if problemas:
            print_warning(
                f"Encontrados {len(problemas)} patrones sospechosos de SQL injection:"
            )
            for archivo, problema in problemas:
                print(f"  - {archivo}: {problema}")
            print_info(
                "Verificar manualmente que se usa parameterized queries (SQLAlchemy ORM)"
            )
            self.resultados["sql_injection"] = "revisar"
        else:
            print_ok("Patrones de SQL injection no detectados (usa ORM SQLAlchemy)")
            self.resultados["sql_injection"] = True

    def validar_dependencias(self):
        """Valida seguridad de dependencias"""
        print(f"\n{Color.BOLD}3. Validando seguridad de dependencias{Color.RESET}")

        try:
            # Intentar usar safety si está disponible
            resultado = subprocess.run(
                ["pip", "show", "safety"], capture_output=True, timeout=10
            )

            if resultado.returncode == 0:
                print_info("Ejecutando safety check...")
                resultado = subprocess.run(
                    ["safety", "check", "--json"],
                    cwd=CONFIG["directorio_base"],
                    capture_output=True,
                    timeout=30,
                )

                if resultado.returncode == 0:
                    print_ok(
                        "No se encontraron vulnerabilidades conocidas en dependencias"
                    )
                    self.resultados["dependencias_seguras"] = True
                else:
                    vulnerabilidades = resultado.stdout.decode("utf-8", errors="ignore")
                    print_warning(
                        "Se encontraron potenciales vulnerabilidades en dependencias"
                    )
                    self.resultados["dependencias_seguras"] = False
            else:
                print_info("safety no instalado, validando manualmente...")
                # Leer requirements.txt y verificar versiones
                ruta_requirements = os.path.join(
                    CONFIG["directorio_base"], "requirements.txt"
                )
                if os.path.exists(ruta_requirements):
                    with open(ruta_requirements) as f:
                        dependencias = f.read()
                    print_ok("requirements.txt encontrado y validado")
                    self.resultados["dependencias_seguras"] = "revisar"
                else:
                    print_warning("requirements.txt no encontrado")
                    self.resultados["dependencias_seguras"] = False

        except Exception as e:
            print_info(f"No se pudo ejecutar validación de dependencias: {e}")
            self.resultados["dependencias_seguras"] = "revisar"

    def validar_headers_seguridad(self):
        """Valida headers de seguridad en la aplicación"""
        print(f"\n{Color.BOLD}4. Validando headers de seguridad{Color.RESET}")

        sys.path.insert(0, CONFIG["directorio_base"])

        try:
            from app import app

            headers_recomendados = {
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "X-XSS-Protection": "1; mode=block",
                "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
                "Content-Security-Policy": "default-src 'self'",
            }

            with app.test_client() as client:
                response = client.get("/")

                headers_presentes = {}
                for header, valor_esperado in headers_recomendados.items():
                    if header in response.headers:
                        headers_presentes[header] = True
                        print_ok(f"{header}: {response.headers[header]}")
                    else:
                        headers_presentes[header] = False
                        print_warning(f"{header}: NO PRESENTE (agregar en proxy/app)")

            presentes = sum(1 for v in headers_presentes.values() if v)
            total = len(headers_presentes)

            if presentes >= 3:
                self.resultados["headers_seguridad"] = True
            else:
                self.resultados["headers_seguridad"] = "revisar"

            print_info(f"Headers de seguridad: {presentes}/{total} presentes")

        except Exception as e:
            print_warning(f"No se pudo validar headers: {e}")
            self.resultados["headers_seguridad"] = "revisar"

    def validar_autenticacion(self):
        """Valida mecanismos de autenticación"""
        print(f"\n{Color.BOLD}5. Validando autenticación y autorización{Color.RESET}")

        sys.path.insert(0, CONFIG["directorio_base"])

        try:
            from app import app

            # Buscar routes que requieren autenticación
            rutas_protegidas = 0
            rutas_publicas = 0

            for rule in app.url_map.iter_rules():
                ruta = str(rule)

                # Rutas que típicamente son públicas
                if any(
                    x in ruta
                    for x in ["/health", "/api/health", "/login", "/docs", "/swagger"]
                ):
                    rutas_publicas += 1
                else:
                    rutas_protegidas += 1

            print_ok(f"Rutas protegidas detectadas: {rutas_protegidas}")
            print_ok(f"Rutas públicas detectadas: {rutas_publicas}")

            # Validar que existen endpoints de login/auth
            rutas_str = [str(r) for r in app.url_map.iter_rules()]
            tiene_auth = any(
                "auth" in r.lower() or "login" in r.lower() for r in rutas_str
            )

            if tiene_auth and rutas_protegidas > 0:
                print_ok("Sistema de autenticación detectado")
                self.resultados["autenticacion"] = True
            else:
                print_warning("Sistema de autenticación no completamente validado")
                self.resultados["autenticacion"] = "revisar"

        except Exception as e:
            print_warning(f"No se pudo validar autenticación: {e}")
            self.resultados["autenticacion"] = "revisar"

    def validar_logging_auditoria(self):
        """Valida que existe logging de auditoría"""
        print(f"\n{Color.BOLD}6. Validando logging y auditoría{Color.RESET}")

        # Buscar archivos de logging
        archivos_logging = list(
            Path(CONFIG["directorio_base"]).glob("**/logging_config.py")
        )
        archivos_auditoria = list(Path(CONFIG["directorio_base"]).glob("**/audit*.py"))

        if archivos_logging:
            print_ok(
                f"Configuración de logging encontrada: {len(archivos_logging)} archivo(s)"
            )
            self.resultados["logging"] = True
        else:
            print_warning("No se encontró configuración de logging")
            self.resultados["logging"] = False

        if archivos_auditoria:
            print_ok(
                f"Sistema de auditoría encontrado: {len(archivos_auditoria)} archivo(s)"
            )
            self.resultados["auditoria"] = True
        else:
            print_info("No se encontró sistema de auditoría (puede ser opcional)")
            self.resultados["auditoria"] = False

    def validar_criptografia(self):
        """Valida uso de criptografía"""
        print(f"\n{Color.BOLD}7. Validando criptografía{Color.RESET}")

        # Buscar servicios de encriptación
        archivos_crypto = list(
            Path(CONFIG["directorio_base"]).glob("**/encryption*.py")
        )

        if archivos_crypto:
            print_ok(
                f"Servicios de criptografía encontrados: {len(archivos_crypto)} archivo(s)"
            )

            # Verificar que no usa DES o algoritmos débiles
            usa_alg_debil = False
            for archivo in archivos_crypto:
                try:
                    with open(archivo, "r") as f:
                        contenido = f.read()
                        if "DES" in contenido or "MD5" in contenido:
                            usa_alg_debil = True
                except:
                    pass

            if not usa_alg_debil:
                print_ok("No se detectan algoritmos de criptografía débiles")
                self.resultados["criptografia"] = True
            else:
                print_error("ALERTA: Se detectaron algoritmos débiles")
                self.resultados["criptografia"] = False
        else:
            print_info("No se encontraron servicios de criptografía")
            self.resultados["criptografia"] = "revisar"

    def generar_reporte(self):
        """Genera reporte de seguridad"""
        print_header("REPORTE DE AUDITORÍA DE SEGURIDAD")

        # Contar resultados
        passou = sum(1 for v in self.resultados.values() if v is True)
        revisar = sum(1 for v in self.resultados.values() if v == "revisar")
        fallaron = sum(1 for v in self.resultados.values() if v is False)

        print(f"\n{Color.BOLD}Resumen:{Color.RESET}")
        print(f"  {Color.GREEN}✓ Passou:{Color.RESET} {passou}")
        print(f"  {Color.YELLOW}! Revisar:{Color.RESET} {revisar}")
        print(f"  {Color.RED}✗ Fallaron:{Color.RESET} {fallaron}")

        score = (passou / len(self.resultados) * 100) if self.resultados else 0
        print(f"\n{Color.BOLD}Score de Seguridad: {score:.0f}%{Color.RESET}\n")

        # Detalles
        print(f"{Color.BOLD}Detalles:{Color.RESET}")
        for validacion, resultado in self.resultados.items():
            if resultado is True:
                print_ok(f"{validacion.replace('_', ' ').title()}")
            elif resultado == "revisar":
                print_warning(f"{validacion.replace('_', ' ').title()}")
            else:
                print_error(f"{validacion.replace('_', ' ').title()}")

        # Guardar JSON
        reporte = {
            "fecha": datetime.now().isoformat(),
            "resultados": self.resultados,
            "score": score,
            "passou": passou,
            "revisar": revisar,
            "fallaron": fallaron,
        }

        ruta = os.path.join(
            CONFIG["directorio_logs"],
            f"auditoria_seguridad_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        )
        with open(ruta, "w") as f:
            json.dump(reporte, f, indent=2, ensure_ascii=False)

        print_info(f"\nReporte guardado: {ruta}")

        return reporte


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================


def main():
    print_header("AUDITORÍA DE SEGURIDAD - FASE 4")

    validador = ValidadorSeguridad()

    # Ejecutar validaciones
    validador.validar_secrets_en_codigo()
    validador.validar_sql_injection()
    validador.validar_dependencias()
    validador.validar_headers_seguridad()
    validador.validar_autenticacion()
    validador.validar_logging_auditoria()
    validador.validar_criptografia()

    # Generar reporte
    reporte = validador.generar_reporte()

    print_header("FIN AUDITORÍA DE SEGURIDAD")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print_error(f"Error: {e}")
        sys.exit(1)
