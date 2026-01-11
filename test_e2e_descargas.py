#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 3 OPCION 1: Testing E2E - Descargas Reales PDF/Excel
Script de validación end-to-end con descargas reales y pruebas de integridad
"""

import sys
import os
import json
import time
import requests
from datetime import datetime
from pathlib import Path
from io import BytesIO

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configuración
CONFIG = {
    "BASE_URL": "http://127.0.0.1:5000",
    "TIMEOUT": 30,
    "RETRY_ATTEMPTS": 3,
    "DOWNLOAD_DIR": "test_output/e2e_downloads",
}


class TestadorE2E:
    """Tester para E2E de exportación PDF/Excel"""

    def __init__(self):
        self.resultados = {
            "pdf_tests": [],
            "excel_tests": [],
            "errors": [],
            "timestamps": [],
        }
        self.token = None
        os.makedirs(CONFIG["DOWNLOAD_DIR"], exist_ok=True)

    def log(self, mensaje, tipo="INFO"):
        """Log con timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        prefijo = {"INFO": "[*]", "OK": "[OK]", "ERROR": "[XX]", "WARNING": "[!]"}.get(
            tipo, "[*]"
        )
        print(f"{prefijo} {timestamp} - {mensaje}")

    def obtener_token(self):
        """Obtiene token JWT para autenticación"""
        self.log("Obteniendo token JWT...")
        try:
            # Crear usuario de prueba si no existe
            respuesta = requests.post(
                f"{CONFIG['BASE_URL']}/api/auth/login",
                json={"username": "admin", "password": "admin123"},
                timeout=CONFIG["TIMEOUT"],
            )

            if respuesta.status_code == 200:
                self.token = respuesta.json().get("access_token")
                self.log(f"Token obtenido correctamente", "OK")
                return True
            else:
                self.log(f"Error autenticación: {respuesta.status_code}", "ERROR")
                return False
        except Exception as e:
            self.log(f"Error obteniendo token: {e}", "ERROR")
            return False

    def verificar_servidor(self):
        """Verifica que el servidor esté disponible"""
        self.log("Verificando disponibilidad del servidor...")
        try:
            respuesta = requests.get(
                f"{CONFIG['BASE_URL']}/health", timeout=CONFIG["TIMEOUT"]
            )
            if respuesta.status_code == 200:
                self.log("Servidor disponible", "OK")
                return True
            else:
                self.log(f"Servidor respondió con {respuesta.status_code}", "WARNING")
                return False
        except requests.exceptions.ConnectionError:
            self.log(
                "No se puede conectar al servidor. Asegúrate que app.py está corriendo",
                "ERROR",
            )
            return False
        except Exception as e:
            self.log(f"Error verificando servidor: {e}", "ERROR")
            return False

    def descargar_pdf_inventario(self):
        """Descarga reporte PDF de inventario"""
        self.log("Descargando PDF de inventario...")

        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

            respuesta = requests.get(
                f"{CONFIG['BASE_URL']}/api/exportacion/inventario/pdf?formato=completo",
                headers=headers,
                timeout=CONFIG["TIMEOUT"],
            )

            if respuesta.status_code == 200:
                # Verificar que es PDF
                if respuesta.headers.get("content-type", "").startswith(
                    "application/pdf"
                ):
                    # Guardar archivo
                    filename = f"{CONFIG['DOWNLOAD_DIR']}/inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    with open(filename, "wb") as f:
                        f.write(respuesta.content)

                    tamanyo = len(respuesta.content)
                    self.log(f"PDF descargado exitosamente ({tamanyo} bytes)", "OK")

                    self.resultados["pdf_tests"].append(
                        {
                            "nombre": "PDF Inventario",
                            "estado": "PASADO",
                            "tamanyo": tamanyo,
                            "archivo": filename,
                            "content_type": respuesta.headers.get("content-type"),
                            "timestamp": datetime.now().isoformat(),
                        }
                    )
                    return True
                else:
                    self.log(
                        f"Content-Type inválido: {respuesta.headers.get('content-type')}",
                        "ERROR",
                    )
                    return False
            else:
                self.log(
                    f"Error {respuesta.status_code}: {respuesta.text[:100]}", "ERROR"
                )
                return False

        except Exception as e:
            self.log(f"Error descargando PDF: {e}", "ERROR")
            return False

    def descargar_excel_inventario(self):
        """Descarga reporte Excel de inventario"""
        self.log("Descargando Excel de inventario...")

        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

            respuesta = requests.get(
                f"{CONFIG['BASE_URL']}/api/exportacion/inventario/excel",
                headers=headers,
                timeout=CONFIG["TIMEOUT"],
            )

            if respuesta.status_code == 200:
                # Verificar que es Excel
                expected_types = [
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    "application/vnd.ms-excel",
                ]
                content_type = respuesta.headers.get("content-type", "")

                if any(t in content_type for t in expected_types):
                    # Guardar archivo
                    filename = f"{CONFIG['DOWNLOAD_DIR']}/inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                    with open(filename, "wb") as f:
                        f.write(respuesta.content)

                    tamanyo = len(respuesta.content)
                    self.log(f"Excel descargado exitosamente ({tamanyo} bytes)", "OK")

                    self.resultados["excel_tests"].append(
                        {
                            "nombre": "Excel Inventario",
                            "estado": "PASADO",
                            "tamanyo": tamanyo,
                            "archivo": filename,
                            "content_type": content_type,
                            "timestamp": datetime.now().isoformat(),
                        }
                    )
                    return True
                else:
                    self.log(f"Content-Type inválido: {content_type}", "ERROR")
                    return False
            else:
                self.log(
                    f"Error {respuesta.status_code}: {respuesta.text[:100]}", "ERROR"
                )
                return False

        except Exception as e:
            self.log(f"Error descargando Excel: {e}", "ERROR")
            return False

    def descargar_pdf_requisiciones(self):
        """Descarga reporte PDF de requisiciones"""
        self.log("Descargando PDF de requisiciones...")

        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

            respuesta = requests.get(
                f"{CONFIG['BASE_URL']}/api/exportacion/requisiciones/pdf",
                headers=headers,
                timeout=CONFIG["TIMEOUT"],
            )

            if respuesta.status_code == 200:
                if respuesta.headers.get("content-type", "").startswith(
                    "application/pdf"
                ):
                    filename = f"{CONFIG['DOWNLOAD_DIR']}/requisiciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
                    with open(filename, "wb") as f:
                        f.write(respuesta.content)

                    tamanyo = len(respuesta.content)
                    self.log(f"PDF de requisiciones descargado ({tamanyo} bytes)", "OK")

                    self.resultados["pdf_tests"].append(
                        {
                            "nombre": "PDF Requisiciones",
                            "estado": "PASADO",
                            "tamanyo": tamanyo,
                            "archivo": filename,
                            "content_type": respuesta.headers.get("content-type"),
                            "timestamp": datetime.now().isoformat(),
                        }
                    )
                    return True
            else:
                self.log(f"Error {respuesta.status_code}", "ERROR")
                return False

        except Exception as e:
            self.log(f"Error: {e}", "ERROR")
            return False

    def descargar_excel_requisiciones(self):
        """Descarga reporte Excel de requisiciones"""
        self.log("Descargando Excel de requisiciones...")

        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

            respuesta = requests.get(
                f"{CONFIG['BASE_URL']}/api/exportacion/requisiciones/excel",
                headers=headers,
                timeout=CONFIG["TIMEOUT"],
            )

            if respuesta.status_code == 200:
                content_type = respuesta.headers.get("content-type", "")
                if "spreadsheet" in content_type or "excel" in content_type:
                    filename = f"{CONFIG['DOWNLOAD_DIR']}/requisiciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
                    with open(filename, "wb") as f:
                        f.write(respuesta.content)

                    tamanyo = len(respuesta.content)
                    self.log(
                        f"Excel de requisiciones descargado ({tamanyo} bytes)", "OK"
                    )

                    self.resultados["excel_tests"].append(
                        {
                            "nombre": "Excel Requisiciones",
                            "estado": "PASADO",
                            "tamanyo": tamanyo,
                            "archivo": filename,
                            "content_type": content_type,
                            "timestamp": datetime.now().isoformat(),
                        }
                    )
                    return True
            else:
                self.log(f"Error {respuesta.status_code}", "ERROR")
                return False

        except Exception as e:
            self.log(f"Error: {e}", "ERROR")
            return False

    def verificar_estado_servicio(self):
        """Verifica el estado del servicio de exportación"""
        self.log("Verificando estado del servicio de exportación...")

        try:
            respuesta = requests.get(
                f"{CONFIG['BASE_URL']}/api/exportacion/estado",
                timeout=CONFIG["TIMEOUT"],
            )

            if respuesta.status_code == 200:
                data = respuesta.json()
                estado = data.get("estado")
                servicios = data.get("servicios", [])

                if estado == "operacional":
                    self.log(
                        f"Servicio operacional. Servicios: {', '.join(servicios)}", "OK"
                    )
                    return True
                else:
                    self.log(f"Servicio en estado: {estado}", "WARNING")
                    return False
            else:
                self.log(f"Error {respuesta.status_code}", "ERROR")
                return False

        except Exception as e:
            self.log(f"Error: {e}", "ERROR")
            return False

    def prueba_carga_basica(self):
        """Prueba básica de carga (5 descargas concurrentes simuladas)"""
        self.log("Ejecutando prueba de carga básica (5 descargas)...")

        tiempos = []
        exitos = 0

        try:
            headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}

            for i in range(5):
                inicio = time.time()

                respuesta = requests.get(
                    f"{CONFIG['BASE_URL']}/api/exportacion/inventario/pdf",
                    headers=headers,
                    timeout=CONFIG["TIMEOUT"],
                )

                tiempo_transcurrido = time.time() - inicio
                tiempos.append(tiempo_transcurrido)

                if respuesta.status_code == 200:
                    exitos += 1
                    self.log(
                        f"  Descarga {i+1}: OK ({tiempo_transcurrido:.2f}s, {len(respuesta.content)} bytes)",
                        "OK",
                    )
                else:
                    self.log(
                        f"  Descarga {i+1}: FALLÓ ({respuesta.status_code})", "ERROR"
                    )

            promedio = sum(tiempos) / len(tiempos) if tiempos else 0
            self.log(
                f"Carga completada: {exitos}/5 exitosas, promedio {promedio:.2f}s", "OK"
            )

            self.resultados["pdf_tests"].append(
                {
                    "nombre": "Prueba de Carga",
                    "estado": "COMPLETADA",
                    "descargas_exitosas": exitos,
                    "promedio_tiempo": promedio,
                    "tiempo_minimo": min(tiempos) if tiempos else 0,
                    "tiempo_maximo": max(tiempos) if tiempos else 0,
                    "timestamp": datetime.now().isoformat(),
                }
            )

            return exitos >= 4  # Al menos 4 de 5

        except Exception as e:
            self.log(f"Error en prueba de carga: {e}", "ERROR")
            return False

    def generar_reporte(self):
        """Genera reporte final de testing"""
        self.log("\n" + "=" * 70)
        self.log("REPORTE DE TESTING E2E - EXPORTACION PINFRA")
        self.log("=" * 70 + "\n")

        # Resumen
        total_pdf = len(self.resultados["pdf_tests"])
        total_excel = len(self.resultados["excel_tests"])

        self.log(f"RESUMEN GENERAL:")
        self.log(f"  Tests PDF ejecutados: {total_pdf}")
        self.log(f"  Tests Excel ejecutados: {total_excel}")
        self.log(f"  Total tests: {total_pdf + total_excel}\n")

        # Detalle PDF
        if self.resultados["pdf_tests"]:
            self.log("RESULTADOS PDF:")
            for test in self.resultados["pdf_tests"]:
                self.log(
                    f"  {test.get('nombre', 'Test'):<30} - {test.get('estado', 'DESCONOCIDO')}"
                )
                if "tamanyo" in test:
                    self.log(f"    Tamaño: {test['tamanyo']} bytes")
                if "promedio_tiempo" in test:
                    self.log(f"    Tiempo promedio: {test['promedio_tiempo']:.2f}s")
            self.log("")

        # Detalle Excel
        if self.resultados["excel_tests"]:
            self.log("RESULTADOS EXCEL:")
            for test in self.resultados["excel_tests"]:
                self.log(
                    f"  {test.get('nombre', 'Test'):<30} - {test.get('estado', 'DESCONOCIDO')}"
                )
                if "tamanyo" in test:
                    self.log(f"    Tamaño: {test['tamanyo']} bytes")
            self.log("")

        # Errores
        if self.resultados["errors"]:
            self.log("ERRORES:")
            for error in self.resultados["errors"]:
                self.log(f"  {error}", "ERROR")
            self.log("")

        # Guardar reporte JSON
        reporte_file = f"{CONFIG['DOWNLOAD_DIR']}/reporte_e2e_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(reporte_file, "w", encoding="utf-8") as f:
            json.dump(self.resultados, f, indent=2, ensure_ascii=False)

        self.log(f"Reporte guardado en: {reporte_file}", "OK")
        self.log("=" * 70 + "\n")

    def ejecutar(self):
        """Ejecuta todas las pruebas"""
        self.log("INICIANDO TESTING E2E - FASE 3 OPCION 1")
        self.log("=" * 70)

        # 1. Verificar servidor
        if not self.verificar_servidor():
            self.log(
                "No se puede continuar sin servidor. Inicia: python app.py", "ERROR"
            )
            return False

        # 2. Verificar estado de exportación
        self.verificar_estado_servicio()

        # 3. Obtener token (opcional, algunos endpoints pueden ser públicos)
        self.obtener_token()

        # 4. Ejecutar descargas
        self.log("\n" + "-" * 70)
        self.log("DESCARGANDO ARCHIVOS")
        self.log("-" * 70 + "\n")

        self.descargar_pdf_inventario()
        time.sleep(0.5)

        self.descargar_excel_inventario()
        time.sleep(0.5)

        self.descargar_pdf_requisiciones()
        time.sleep(0.5)

        self.descargar_excel_requisiciones()
        time.sleep(0.5)

        # 5. Prueba de carga
        self.log("\n" + "-" * 70)
        self.log("PRUEBA DE CARGA")
        self.log("-" * 70 + "\n")

        self.prueba_carga_basica()

        # 6. Generar reporte
        self.generar_reporte()

        return True


def main():
    """Función principal"""
    tester = TestadorE2E()
    tester.ejecutar()


if __name__ == "__main__":
    main()
