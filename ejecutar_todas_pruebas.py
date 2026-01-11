#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 3 OPCION 1: ORQUESTADOR MAESTRO DE PRUEBAS E2E
Ejecuta todas las pruebas y genera un reporte completo
"""

import sys
import os
import subprocess
import json
from datetime import datetime
import time


class OrquestadorPruebas:
    """Ejecuta y coordina todas las pruebas E2E"""

    def __init__(self):
        self.resultados_maestro = {
            "fecha": datetime.now().isoformat(),
            "duracion_total": 0,
            "pruebas": [],
        }
        self.tiempo_inicio = time.time()

    def ejecutar_script(self, archivo, nombre):
        """Ejecuta un script de prueba"""
        print(f"\n{'='*70}")
        print(f"EJECUTANDO: {nombre}")
        print(f"Script: {archivo}")
        print("=" * 70 + "\n")

        inicio = time.time()
        try:
            resultado = subprocess.run(
                [sys.executable, archivo], capture_output=True, text=True, timeout=300
            )

            duracion = time.time() - inicio
            exitoso = resultado.returncode == 0

            print(resultado.stdout)
            if resultado.stderr:
                print("STDERR:", resultado.stderr)

            estado = "✓ PASÓ" if exitoso else "✗ FALLÓ"
            print(f"\n[{estado}] Completado en {duracion:.1f}s\n")

            self.resultados_maestro["pruebas"].append(
                {
                    "nombre": nombre,
                    "archivo": archivo,
                    "exitoso": exitoso,
                    "duracion": duracion,
                    "returncode": resultado.returncode,
                }
            )

            return exitoso

        except subprocess.TimeoutExpired:
            print(f"✗ TIMEOUT: {nombre} tomó más de 5 minutos")
            self.resultados_maestro["pruebas"].append(
                {
                    "nombre": nombre,
                    "archivo": archivo,
                    "exitoso": False,
                    "error": "Timeout",
                }
            )
            return False
        except Exception as e:
            print(f"✗ ERROR: {e}")
            self.resultados_maestro["pruebas"].append(
                {
                    "nombre": nombre,
                    "archivo": archivo,
                    "exitoso": False,
                    "error": str(e),
                }
            )
            return False

    def imprimir_banner(self):
        """Imprime banner principal"""
        print("\n")
        print("╔" + "=" * 68 + "╗")
        print("║" + " " * 68 + "║")
        print("║" + "SUITE COMPLETA DE PRUEBAS E2E".center(68) + "║")
        print("║" + "FASE 3 OPCION 1: TESTING".center(68) + "║")
        print("║" + " " * 68 + "║")
        print(
            "║"
            + f"Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}".center(68)
            + "║"
        )
        print("║" + " " * 68 + "║")
        print("╚" + "=" * 68 + "╝\n")

        print("PRUEBAS A EJECUTAR:")
        print("  1. test_e2e_descargas.py       - Pruebas E2E básicas")
        print("  2. test_carga_completo.py      - Pruebas de carga y performance")
        print("  3. test_caracteres_especiales.py - Validación de encoding")
        print("  4. test_seguridad.py           - Pruebas de seguridad")
        print("  5. test_validacion_formatos.py - Validación de archivos")
        print("\n" + "=" * 70 + "\n")

    def ejecutar_todas(self):
        """Ejecuta todas las pruebas"""
        self.imprimir_banner()

        # Verificar servidor
        print("Verificando que Flask esté corriendo...")
        import requests

        try:
            requests.get("http://localhost:5000/health", timeout=5)
            print("✓ Servidor disponible\n")
        except:
            print("✗ ERROR: Flask no está disponible")
            print("  Ejecuta: python app.py en otra terminal\n")
            return False

        # Crear directorio de salida
        os.makedirs("test_output", exist_ok=True)

        # Ejecutar pruebas en orden
        pruebas = [
            ("test_e2e_descargas.py", "Pruebas E2E Básicas"),
            ("test_validacion_formatos.py", "Validación de Formatos"),
            ("test_caracteres_especiales.py", "Validación de Caracteres"),
            ("test_carga_completo.py", "Pruebas de Carga"),
            ("test_seguridad.py", "Pruebas de Seguridad"),
        ]

        resultados_ejecucion = []
        for archivo, nombre in pruebas:
            if os.path.exists(archivo):
                exitoso = self.ejecutar_script(archivo, nombre)
                resultados_ejecucion.append((nombre, exitoso))
                time.sleep(1)  # Pequeña pausa entre pruebas
            else:
                print(f"⚠ Archivo no encontrado: {archivo}\n")

        # Calcular duración total
        self.resultados_maestro["duracion_total"] = time.time() - self.tiempo_inicio

        # Resumen final
        self.imprimir_resumen(resultados_ejecucion)

        # Guardar resultados maestro
        self.guardar_resultados_maestro()

        return all(exitoso for _, exitoso in resultados_ejecucion)

    def imprimir_resumen(self, resultados_ejecucion):
        """Imprime resumen final"""
        print("\n")
        print("╔" + "=" * 68 + "╗")
        print("║" + " " * 68 + "║")
        print("║" + "RESUMEN FINAL - SUITE DE PRUEBAS E2E".center(68) + "║")
        print("║" + " " * 68 + "║")
        print("╚" + "=" * 68 + "╝\n")

        exitosas = sum(1 for _, exitoso in resultados_ejecucion if exitoso)
        total = len(resultados_ejecucion)

        print("RESULTADOS:")
        for nombre, exitoso in resultados_ejecucion:
            estado = "✓ PASÓ" if exitoso else "✗ FALLÓ"
            print(f"  [{estado}] {nombre}")

        print(f"\nTOTAL: {exitosas}/{total} pruebas completadas exitosamente")
        print(f"Tasa de éxito: {(exitosas/total*100) if total > 0 else 0:.1f}%")
        print(f"Tiempo total: {self.resultados_maestro['duracion_total']:.1f}s")

        print("\nARCHIVOS GENERADOS:")
        test_output = "test_output"
        if os.path.exists(test_output):
            archivos = sorted([f for f in os.listdir(test_output)])
            for archivo in archivos[:10]:  # Mostrar primeros 10
                tamaño = os.path.getsize(os.path.join(test_output, archivo))
                print(f"  - {archivo} ({tamaño} bytes)")
            if len(archivos) > 10:
                print(f"  ... y {len(archivos)-10} archivos más")

        print("\n" + "=" * 70)
        print("\nPRÓXIMOS PASOS:")
        print("1. Revisar JSON reports en test_output/")
        print("2. Validar archivos PDF/Excel descargados")
        print("3. Ejecutar pruebas manuales en navegador (Chrome, Firefox, Edge)")
        print("4. Verificar responsividad en móvil")
        print("5. Documentar resultados finales")
        print("\n" + "=" * 70 + "\n")

    def guardar_resultados_maestro(self):
        """Guarda resultados maestro en JSON"""
        archivo = f"test_output/reporte_maestro_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(archivo, "w", encoding="utf-8") as f:
            json.dump(self.resultados_maestro, f, indent=2, ensure_ascii=False)

        print(f"Reporte maestro guardado en: {archivo}\n")


def main():
    """Función principal"""
    orquestador = OrquestadorPruebas()
    exitoso = orquestador.ejecutar_todas()

    # Retornar código de salida apropiado
    sys.exit(0 if exitoso else 1)


if __name__ == "__main__":
    main()
