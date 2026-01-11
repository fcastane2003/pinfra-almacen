#!/usr/bin/env python
"""
FASE 5: TESTING COMPLETO - PRUEBAS SIN AUTENTICACIÓN
Validar estructura HTML, endpoints, y funcionalidades
"""

import requests
import json

BASE_URL = "http://localhost:5000"

print("\n" + "=" * 80)
print("FASE 5: TESTING COMPLETO - ESTRUCTURA Y FUNCIONALIDADES")
print("=" * 80)

# Paso 1: Validar página sin autenticación (solo estructura)
print("\n[PASO 1] Validar estructura HTML sin autenticación")
print("-" * 80)

try:
    # Intenta acceder directamente
    response = requests.get(f"{BASE_URL}/reportes", timeout=5, allow_redirects=False)
    print(f"Status code: {response.status_code}")

    if response.status_code in [200, 401]:
        # Incluso si es 401, podría tener HTML
        if response.text:
            html = response.text
            print(f"✓ Respuesta recibida: {len(html):,} caracteres")
        else:
            print(f"? Respuesta vacía")
            html = ""
    else:
        print(f"? Status inesperado: {response.status_code}")
        html = ""

except Exception as e:
    print(f"✗ Error: {e}")
    html = ""

# Paso 2: Validar archivos en disco
print("\n[PASO 2] Validar archivos en servidor")
print("-" * 80)

from pathlib import Path

files = {
    "reportes.html": "templates/modules/reportes.html",
    "reportes.js": "static/js/reportes.js",
}

for name, path in files.items():
    full_path = Path(path)
    if full_path.exists():
        size = full_path.stat().st_size
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        print(f"✓ {name}: {size:,} bytes")
        html += content  # Combinar para validación
    else:
        print(f"✗ {name}: NO EXISTE")

# Paso 3: Validar elementos HTML
print("\n[PASO 3] Validar elementos HTML en archivos")
print("-" * 80)

elements_check = {
    "Canvas Doughnut": "graficoDistribucion",
    "Canvas Bar": "graficoProductos",
    "Canvas Line": "graficoFlujo",
    "Botón Exportar": 'onclick="exportarExcel()"',
    "Botón Imprimir": 'onclick="imprimirReporte()"',
    "Botón Refrescar": 'onclick="cargarTodoNuevosEndpoints()"',
    "Botón Filtros": 'onclick="cargarTodoNuevosEndpoints()"',
    "Chart.js CDN": "chart.js@3.9.1",
    "html2pdf CDN": "html2pdf",
    "xlsx CDN": "xlsx",
}

found_count = 0
for name, pattern in elements_check.items():
    if pattern.lower() in html.lower():
        print(f"✓ {name}")
        found_count += 1
    else:
        print(f"✗ {name}")

print(f"\nElementos encontrados: {found_count}/{len(elements_check)}")

# Paso 4: Validar funciones JavaScript
print("\n[PASO 4] Validar funciones JavaScript")
print("-" * 80)

functions = [
    "cargarDatosNuevosEndpoints",
    "renderizarTablaLotesFIFO",
    "renderizarTablaMoveimientosDetallados",
    "renderizarKPIs",
    "renderizarBalance",
    "cargarTodoNuevosEndpoints",
    "exportarPDF",
    "exportarExcel",
    "imprimirReporte",
]

func_count = 0
for func in functions:
    if func in html:
        print(f"✓ {func}()")
        func_count += 1
    else:
        print(f"✗ {func}()")

print(f"\nFunciones encontradas: {func_count}/{len(functions)}")

# Paso 5: Validar endpoints API
print("\n[PASO 5] Validar endpoints API (sin autenticación)")
print("-" * 80)

endpoints = [
    "/api/reportes/lotes-fifo",
    "/api/reportes/movimientos-detallados",
    "/api/reportes/balance-financiero",
    "/api/reportes/kpis",
]

endpoint_count = 0
for endpoint in endpoints:
    try:
        r = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
        # 401 significa que existe pero requiere autenticación
        if r.status_code in [200, 401]:
            print(f"✓ {endpoint}: {r.status_code}")
            endpoint_count += 1
        else:
            print(f"✗ {endpoint}: {r.status_code}")
    except Exception as e:
        print(f"✗ {endpoint}: {str(e)[:40]}")

print(f"\nEndpoints disponibles: {endpoint_count}/{len(endpoints)}")

# Paso 6: Resumen
print("\n" + "=" * 80)
print("RESUMEN FASE 5 - TESTING DE ESTRUCTURA")
print("=" * 80)

total_checks = found_count + func_count + endpoint_count
total_possible = len(elements_check) + len(functions) + len(endpoints)

print(f"\n✓ Elementos HTML: {found_count}/{len(elements_check)}")
print(f"✓ Funciones JS: {func_count}/{len(functions)}")
print(f"✓ Endpoints API: {endpoint_count}/{len(endpoints)}")
print(f"\nTOTAL: {total_checks}/{total_possible} validaciones pasadas")

if total_checks == total_possible:
    print("\n✓✓✓ TODAS LAS VALIDACIONES PASADAS ✓✓✓")
    print("\nINSTRUCCIONES PARA TESTING MANUAL:")
    print(
        """
1. Abre tu navegador web
2. Accede a: http://localhost:5000/reportes
3. Auténticate con usuario "admin"
4. Verifica que la página carga sin errores
5. Click en tab "Gráficos" para ver 3 gráficos Chart.js
6. Prueba los botones:
   - EXPORTAR: Debe descargar Excel
   - IMPRIMIR: Debe abrir diálogo de impresión
   - REFRESCAR: Debe recargar datos
7. Abre la consola F12 (Developer Tools)
   - Pestaña Console
   - NO debe haber errores en rojo
8. Prueba aplicar filtros y verifica que datos se actualizan
9. Verifica que todos los 7 tabs son funcionales
    """
    )
else:
    print(f"\n⚠ {total_possible - total_checks} validaciones fallaron")

print("\n" + "=" * 80)
