"""
Test completo de todos los endpoints de REPORTES
Verifica que todos los endpoints responden correctamente
"""

import requests
import json
import time
from datetime import datetime, timedelta

BASE_URL = "http://localhost:5000"
TIMEOUT = 10


def test_reportes_endpoints():
    """Test de todos los endpoints del módulo REPORTES"""

    print("=" * 80)
    print("TEST COMPLETO - MODULO REPORTES")
    print("=" * 80)
    print()

    # Esperar a que el servidor esté listo
    print("[*] Esperando que el servidor esté listo...")
    time.sleep(3)

    endpoints = [
        # Reportes generales
        ("GET", "/api/reportes/dashboard", "Dashboard principal"),
        ("GET", "/api/reportes/inventario", "Reporte de inventario"),
        ("GET", "/api/reportes/compras", "Reporte de compras"),
        ("GET", "/api/reportes/requisiciones", "Reporte de requisiciones"),
        # Reportes con filtros
        (
            "GET",
            "/api/reportes/inventario?fecha_inicio=2025-01-01&fecha_fin=2026-12-31",
            "Reporte inventario con filtros",
        ),
        ("GET", "/api/reportes/compras?estado=Completada", "Reporte compras filtrado"),
        (
            "GET",
            "/api/reportes/requisiciones?estado=Entregada",
            "Reporte requisiciones filtrado",
        ),
        # Reportes FIFO
        ("GET", "/api/reportes/fifo/trazabilidad", "Reporte FIFO trazabilidad"),
        (
            "GET",
            "/api/reportes/fifo/trazabilidad?producto_id=1",
            "Reporte FIFO trazabilidad por producto",
        ),
        # Exportación
        (
            "GET",
            "/api/reportes/exportar/excel?tipo=inventario",
            "Exportar inventario a Excel",
        ),
        ("GET", "/api/reportes/exportar/pdf?tipo=compras", "Exportar compras a PDF"),
        # Estadísticas
        ("GET", "/api/reportes/estadisticas", "Estadísticas del sistema"),
        ("GET", "/api/reportes/estadisticas/tasa-cumplimiento", "Tasa de cumplimiento"),
        # Análisis
        (
            "GET",
            "/api/reportes/analisis/rotacion-inventario",
            "Análisis rotación inventario",
        ),
        ("GET", "/api/reportes/analisis/proveedores", "Análisis proveedores"),
        ("GET", "/api/reportes/analisis/costos", "Análisis costos"),
    ]

    results = {"ok": [], "error": [], "timeout": [], "exception": []}

    for method, path, description in endpoints:
        try:
            print(f"[TEST] {description}")
            print(f"       {method} {path}")

            url = BASE_URL + path
            response = requests.get(url, timeout=TIMEOUT)
            status = response.status_code

            # Validar respuesta
            if status == 200:
                try:
                    data = response.json()
                    if isinstance(data, dict) and "error" not in data:
                        print(f"       ✓ OK - Status {status}")
                        results["ok"].append(
                            {"path": path, "status": status, "description": description}
                        )
                    else:
                        print(
                            f"       ✗ ERROR - Respuesta con error: {data.get('error', 'Unknown')}"
                        )
                        results["error"].append(
                            {
                                "path": path,
                                "status": status,
                                "error": str(data),
                                "description": description,
                            }
                        )
                except json.JSONDecodeError:
                    # Puede ser un PDF o Excel
                    if len(response.content) > 0:
                        print(
                            f"       ✓ OK - Status {status} (archivo generado: {len(response.content)} bytes)"
                        )
                        results["ok"].append(
                            {"path": path, "status": status, "description": description}
                        )
                    else:
                        print(f"       ✗ ERROR - Contenido vacío")
                        results["error"].append(
                            {"path": path, "status": status, "description": description}
                        )
            elif status == 500:
                print(f"       ✗ ERROR 500 - Error interno del servidor")
                results["error"].append(
                    {
                        "path": path,
                        "status": status,
                        "error": response.text[:200],
                        "description": description,
                    }
                )
            elif status == 404:
                print(f"       ⚠ NOT FOUND - Endpoint no existe")
                results["error"].append(
                    {"path": path, "status": status, "description": description}
                )
            elif status == 401:
                print(f"       ⚠ UNAUTHORIZED - Requiere autenticación")
                results["error"].append(
                    {"path": path, "status": status, "description": description}
                )
            else:
                print(f"       ⚠ Status {status}")
                results["error"].append(
                    {"path": path, "status": status, "description": description}
                )
        except requests.Timeout:
            print(f"       ✗ TIMEOUT - No responde")
            results["timeout"].append({"path": path, "description": description})
        except requests.ConnectionError:
            print(f"       ✗ CONNECTION ERROR - No se pudo conectar")
            results["exception"].append(
                {
                    "path": path,
                    "error": "Connection refused",
                    "description": description,
                }
            )
        except Exception as e:
            print(f"       ✗ EXCEPTION - {str(e)}")
            results["exception"].append(
                {"path": path, "error": str(e), "description": description}
            )

        print()

    # Resumen
    print("=" * 80)
    print("RESUMEN DE PRUEBAS")
    print("=" * 80)
    print()

    total = len(endpoints)
    ok_count = len(results["ok"])
    error_count = len(results["error"])
    timeout_count = len(results["timeout"])
    exception_count = len(results["exception"])

    print(f"Total endpoints testeados: {total}")
    print(f"  ✓ OK:           {ok_count}/{total} ({ok_count*100//total}%)")
    print(f"  ✗ ERRORES:      {error_count}/{total}")
    print(f"  ⏱ TIMEOUTS:     {timeout_count}/{total}")
    print(f"  ⚡ EXCEPCIONES:  {exception_count}/{total}")
    print()

    if error_count > 0:
        print("DETALLES DE ERRORES:")
        print("-" * 80)
        for err in results["error"]:
            print(f"  {err['path']}")
            print(f"    Status: {err['status']}")
            if "error" in err:
                print(f"    Error: {err['error'][:100]}")
            print()

    if timeout_count > 0:
        print("ENDPOINTS CON TIMEOUT:")
        print("-" * 80)
        for timeout in results["timeout"]:
            print(f"  {timeout['path']}")
        print()

    if exception_count > 0:
        print("ENDPOINTS CON EXCEPCIONES:")
        print("-" * 80)
        for exc in results["exception"]:
            print(f"  {exc['path']}")
            print(f"    Error: {exc['error']}")
        print()

    # Validación final
    print("=" * 80)
    if error_count == 0 and timeout_count == 0 and exception_count == 0:
        print("✓ TODOS LOS ENDPOINTS FUNCIONAN CORRECTAMENTE")
        print("=" * 80)
        return True
    else:
        print("✗ HAY PROBLEMAS EN EL MODULO REPORTES")
        print("=" * 80)
        return False


if __name__ == "__main__":
    test_reportes_endpoints()
