"""
Test simple para ReportesService - TASK 9
"""

import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from src.services.reportes_service import ReportesService

print("=" * 60)
print("TEST SIMPLE: ReportesService - TASK 9")
print("=" * 60)

print("\n[*] Verificando clase ReportesService...")

# Verificar que la clase exista
assert hasattr(
    ReportesService, "generar_reporte_inventario"
), "Método generar_reporte_inventario no encontrado"
assert hasattr(
    ReportesService, "generar_reporte_requisiciones"
), "Método generar_reporte_requisiciones no encontrado"
assert hasattr(
    ReportesService, "generar_reporte_compras"
), "Método generar_reporte_compras no encontrado"
assert hasattr(
    ReportesService, "generar_reporte_facturas"
), "Método generar_reporte_facturas no encontrado"
assert hasattr(
    ReportesService, "generar_reporte_movimientos"
), "Método generar_reporte_movimientos no encontrado"
assert hasattr(
    ReportesService, "exportar_reporte_excel"
), "Método exportar_reporte_excel no encontrado"
assert hasattr(
    ReportesService, "obtener_estadisticas_reporte"
), "Método obtener_estadisticas_reporte no encontrado"

print("[✓] Clase ReportesService cargada correctamente")

# Verificar métodos principales
metodos_publicos = [
    "generar_reporte_inventario",
    "generar_reporte_requisiciones",
    "generar_reporte_compras",
    "generar_reporte_facturas",
    "generar_reporte_movimientos",
    "exportar_reporte_excel",
    "obtener_estadisticas_reporte",
]

print("\n[*] Verificando métodos públicos del servicio (7):")
for metodo in metodos_publicos:
    assert hasattr(ReportesService, metodo), f"Método {metodo} no encontrado"
    print(f"  [✓] {metodo}")

print(f"\n[*] Verificando métodos auxiliares privados (5):")
metodos_privados = [
    "_preparar_excel_inventario",
    "_preparar_excel_requisiciones",
    "_preparar_excel_compras",
    "_preparar_excel_facturas",
    "_preparar_excel_movimientos",
]

for metodo in metodos_privados:
    assert hasattr(ReportesService, metodo), f"Método {metodo} no encontrado"
    print(f"  [✓] {metodo}")

print("\n[*] Verificando método _get_models():")
assert hasattr(ReportesService, "_get_models"), "Método _get_models no encontrado"
print(f"  [✓] _get_models")

print("\n" + "=" * 60)
print("Status: ✓ PASSED (7 métodos públicos + 5 auxiliares + 1 helper)")
print("=" * 60)
print("\nTodos los métodos del ReportesService están disponibles ✓")
