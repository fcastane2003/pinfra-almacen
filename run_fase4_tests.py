#!/usr/bin/env python
"""
FASE 4: Test Runner Ejecutor
=============================

Script para ejecutar todos los tests de FASE 4 secuencialmente
"""

import subprocess
import sys
import time


def run_test(test_file, description):
    """Ejecutar un archivo de test"""
    print("\n" + "=" * 80)
    print(f"EJECUTANDO: {description}")
    print(f"Archivo: {test_file}")
    print("=" * 80)

    try:
        result = subprocess.run(
            [sys.executable, test_file],
            cwd=r"C:\Users\francisco.castaneda\almacen-pinfra",
            capture_output=False,
            timeout=300,
        )

        if result.returncode == 0:
            print(f"✓ {description} - COMPLETADO EXITOSAMENTE\n")
            return True
        else:
            print(f"✗ {description} - FALLÓ (código: {result.returncode})\n")
            return False

    except subprocess.TimeoutExpired:
        print(f"✗ {description} - TIMEOUT (>5 min)\n")
        return False
    except Exception as e:
        print(f"✗ {description} - ERROR: {str(e)}\n")
        return False


def main():
    """Ejecutar todos los tests"""
    print("\n" + "=" * 80)
    print("FASE 4: SUITE DE TESTING COMPLETA")
    print("=" * 80)
    print(f"\nTiempo inicio: {time.strftime('%H:%M:%S')}\n")

    tests = [
        ("test_e2e_complete.py", "Testing End-to-End"),
        ("test_security_audit.py", "Auditoría de Seguridad"),
        ("test_performance.py", "Testing de Performance"),
    ]

    results = []
    start_time = time.time()

    for test_file, description in tests:
        print(f"\n[{len(results)+1}/{len(tests)}] Iniciando {description}...")
        time.sleep(2)
        success = run_test(test_file, description)
        results.append((description, success))
        time.sleep(1)

    # Resumen final
    elapsed = time.time() - start_time

    print("\n" + "=" * 80)
    print("RESUMEN FINAL DE TESTING FASE 4")
    print("=" * 80)

    passed = sum(1 for _, success in results if success)
    failed = len(results) - passed

    print(f"\nResultados:")
    for description, success in results:
        symbol = "✓" if success else "✗"
        status = "PASÓ" if success else "FALLÓ"
        print(f"  {symbol} {description}: {status}")

    print(f"\nTotal: {passed}/{len(results)} tests pasaron")
    print(f"Duración total: {elapsed/60:.1f} minutos\n")

    if failed == 0:
        print("✓ TODOS LOS TESTS PASARON - FASE 4 LISTA PARA DEPLOYMENT")
    else:
        print(f"✗ {failed} TEST(S) FALLIERON - REVISAR ARRIBA")

    print("=" * 80)

    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
