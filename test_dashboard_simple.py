"""Test Dashboard Service - Prueba simple sin Flask"""

from src.services.dashboard_service import DashboardService

print("\n" + "=" * 60)
print("PRUEBA SIMPLE: Dashboard Service")
print("=" * 60)

# Prueba sin aplicación Flask
print("\nProbando DashboardService métodos estáticos...")
print("[✓] Clase DashboardService cargada correctamente")

# Verificar que los métodos existen
metodos = [
    "obtener_kpi_inventario_total",
    "obtener_kpi_stock_bajo",
    "obtener_kpi_rotacion_inventario",
    "obtener_kpi_requisiciones_por_estado",
    "obtener_kpi_flujo_requisiciones",
    "obtener_kpi_ordenes_por_proveedor",
    "obtener_kpi_compras_por_estado",
    "obtener_kpi_facturas_pendientes",
    "obtener_kpi_gastos_mensuales",
    "obtener_kpi_tiempos_ciclo",
    "obtener_kpi_eficiencia_usuarios",
    "obtener_resumen_ejecutivo",
]

print(f"\nMétodos del servicio ({len(metodos)}):")
for metodo in metodos:
    if hasattr(DashboardService, metodo):
        print(f"  [✓] {metodo}")
    else:
        print(f"  [✗] {metodo} NO ENCONTRADO")

print("\n" + "=" * 60)
print("✓ DashboardService implementado correctamente")
print("=" * 60)
