#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 3 OPCIÓN 1: Orquestador Completo
Inicia el servidor Flask, espera a que esté listo, ejecuta todas las pruebas
"""

import subprocess
import sys
import time
import requests
import json
import os
from datetime import datetime
from pathlib import Path

# Configuración
CONFIG = {
    "SERVER_URL": "http://127.0.0.1:5000",
    "TIMEOUT_STARTUP": 30,
    "RETRY_INTERVAL": 1,
    "MAX_RETRIES": 30,
}


def log(mensaje, tipo="INFO"):
    """Registra mensajes con timestamp"""
    prefijo = {"INFO": "[*]", "OK": "[OK]", "ERROR": "[XX]", "WARNING": "[!]"}.get(
        tipo, "[*]"
    )
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"{prefijo} {timestamp} - {mensaje}")


def esperar_servidor(url, max_intentos=30):
    """Espera a que el servidor Flask esté disponible"""
    log(f"Esperando que el servidor esté disponible en {url}...")

    for intento in range(max_intentos):
        try:
            respuesta = requests.get(f"{url}/health", timeout=5)
            if respuesta.status_code == 200:
                log("✓ Servidor disponible", "OK")
                return True
        except:
            pass

        print(".", end="", flush=True)
        time.sleep(CONFIG["RETRY_INTERVAL"])

    log("\n✗ Servidor no respondió después de varios intentos", "ERROR")
    return False


def iniciar_servidor():
    """Inicia el servidor Flask en un proceso separado"""
    log("Iniciando servidor Flask...")

    try:
        # Iniciar Flask en background
        proceso = subprocess.Popen(
            [sys.executable, "app.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=os.getcwd(),
        )

        log(f"Servidor iniciado (PID: {proceso.pid})", "OK")
        return proceso
    except Exception as e:
        log(f"Error iniciando servidor: {e}", "ERROR")
        return None


def ejecutar_pruebas():
    """Ejecuta el orquestador de pruebas"""
    log("Ejecutando suite de pruebas E2E...")

    try:
        resultado = subprocess.run(
            [sys.executable, "ejecutar_todas_pruebas.py"],
            capture_output=True,
            text=True,
            timeout=600,
        )

        # Mostrar output
        if resultado.stdout:
            print(resultado.stdout)

        if resultado.returncode == 0:
            log("✓ Pruebas completadas exitosamente", "OK")
        else:
            log(f"⚠ Pruebas completadas con código {resultado.returncode}", "WARNING")

        return resultado.returncode == 0
    except subprocess.TimeoutExpired:
        log("✗ Timeout ejecutando pruebas", "ERROR")
        return False
    except Exception as e:
        log(f"Error ejecutando pruebas: {e}", "ERROR")
        return False


def detener_servidor(proceso):
    """Detiene el servidor Flask"""
    if proceso:
        log("Deteniendo servidor Flask...")
        try:
            proceso.terminate()
            proceso.wait(timeout=5)
            log("✓ Servidor detenido", "OK")
        except subprocess.TimeoutExpired:
            log("⚠ Forzando cierre del servidor", "WARNING")
            proceso.kill()
            proceso.wait()
        except Exception as e:
            log(f"Error deteniendo servidor: {e}", "WARNING")


def generar_reporte_final(exitoso, inicio):
    """Genera un reporte final"""
    duracion = datetime.now() - inicio

    print("\n" + "=" * 70)
    print("REPORTE FINAL - FASE 3 OPCIÓN 1")
    print("=" * 70)

    estado = "✓ EXITOSO" if exitoso else "✗ FALLIDO"
    print(f"\nEstado General: {estado}")
    print(f"Duración Total: {duracion.total_seconds():.1f}s")
    print(f"Timestamp: {datetime.now().isoformat()}")

    # Verificar reportes generados
    test_output_dir = Path("test_output")
    if test_output_dir.exists():
        reportes = list(test_output_dir.glob("**/*.json"))
        print(f"\nReportes Generados: {len(reportes)}")
        for reporte in reportes:
            size = reporte.stat().st_size
            print(f"  - {reporte.relative_to(test_output_dir)} ({size} bytes)")

    print("\n" + "=" * 70)

    return exitoso


def main():
    """Función principal"""
    print("\n")
    print("╔" + "=" * 68 + "╗")
    print("║" + " " * 68 + "║")
    print("║" + "  FASE 3 OPCIÓN 1: TESTING E2E - EJECUCIÓN COMPLETA".center(68) + "║")
    print("║" + " " * 68 + "║")
    print("╚" + "=" * 68 + "╝")
    print()

    inicio = datetime.now()
    proceso_servidor = None

    try:
        # Paso 1: Iniciar servidor
        proceso_servidor = iniciar_servidor()
        if not proceso_servidor:
            return False

        time.sleep(2)  # Dar tiempo para que inicie

        # Paso 2: Esperar a que esté listo
        if not esperar_servidor(CONFIG["SERVER_URL"]):
            return False

        # Paso 3: Ejecutar pruebas
        pruebas_exitosas = ejecutar_pruebas()

        # Paso 4: Generar reporte
        return generar_reporte_final(pruebas_exitosas, inicio)

    except KeyboardInterrupt:
        log("\n⚠ Interrupción del usuario", "WARNING")
        return False
    except Exception as e:
        log(f"Error inesperado: {e}", "ERROR")
        return False
    finally:
        # Siempre detener el servidor
        if proceso_servidor:
            detener_servidor(proceso_servidor)


if __name__ == "__main__":
    exitoso = main()
    sys.exit(0 if exitoso else 1)
