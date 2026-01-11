"""
Test Suite para Dashboard Service
TASK 8 - Validación de KPIs y endpoints
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.services.dashboard_service import DashboardService
from app import create_app


def test_initialization():
    """Prueba 1: Inicialización de la aplicación"""
    print("\n[1] Inicializando aplicación Flask...")
    try:
        app = create_app()
        with app.app_context():
            print("[✓] Aplicación creada correctamente")

            blueprints = list(app.blueprints.keys())
            print(f"[✓] Blueprints registrados: {len(blueprints)}")

            if "dashboard" in blueprints:
                print("[✓] dashboard_bp registrado correctamente")
            else:
                print("[✗] ERROR: dashboard_bp no encontrado")
                return False

            return True
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_inventario():
    """Prueba 2: KPI Inventario Total"""
    print("\n[2] Probando KPI Inventario Total...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_inventario_total()
            if "error" not in resultado:
                print(f"[✓] Total cantidad: {resultado.get('total_cantidad', 0)}")
                print(f"[✓] Total valor: ${resultado.get('total_valor', 0):,.2f}")
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_stock():
    """Prueba 3: KPI Stock Bajo"""
    print("\n[3] Probando alertas de stock bajo...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_stock_bajo()
            if "error" not in resultado:
                print(f"[✓] Total alertas: {resultado.get('total_alertas', 0)}")
                print(
                    f"[✓] Valor en riesgo: ${resultado.get('valor_total_riesgo', 0):,.2f}"
                )
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_requisiciones():
    """Prueba 4: KPI Requisiciones por Estado"""
    print("\n[4] Probando KPI requisiciones por estado...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_requisiciones_por_estado()
            if "error" not in resultado:
                print(f"[✓] Total requisiciones: {resultado.get('total', 0)}")
                for estado, cant in resultado.get("por_estado", {}).items():
                    print(f"  - {estado}: {cant}")
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_flujo():
    """Prueba 5: KPI Flujo de Requisiciones"""
    print("\n[5] Probando flujo de requisiciones...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_flujo_requisiciones(30)
            if "error" not in resultado:
                print(f"[✓] Total período: {resultado.get('total', 0)}")
                print(f"[✓] Promedio diario: {resultado.get('promedio_diario', 0):.2f}")
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_compras():
    """Prueba 6: KPI Top Proveedores"""
    print("\n[6] Probando KPI de compras...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_ordenes_por_proveedor()
            if "error" not in resultado:
                print(f"[✓] Total proveedores: {resultado.get('total_proveedores', 0)}")
                print(
                    f"[✓] Monto total: ${resultado.get('monto_total_compras', 0):,.2f}"
                )
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_compras_estado():
    """Prueba 7: KPI Órdenes por Estado"""
    print("\n[7] Probando órdenes de compra por estado...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_compras_por_estado()
            if "error" not in resultado:
                print(f"[✓] Total órdenes: {resultado.get('total_ordenes', 0)}")
                print(f"[✓] Monto total: ${resultado.get('monto_total', 0):,.2f}")
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_facturas():
    """Prueba 8: KPI Facturas Pendientes"""
    print("\n[8] Probando facturas pendientes...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_facturas_pendientes()
            if "error" not in resultado:
                print(f"[✓] Total pendientes: {resultado.get('total_pendientes', 0)}")
                print(
                    f"[✓] Monto pendiente: ${resultado.get('monto_pendiente', 0):,.2f}"
                )
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_gastos():
    """Prueba 9: KPI Gastos Mensuales"""
    print("\n[9] Probando gastos mensuales...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_gastos_mensuales(6)
            if "error" not in resultado:
                print(f"[✓] Total: ${resultado.get('total', 0):,.2f}")
                print(
                    f"[✓] Promedio mensual: ${resultado.get('promedio_mensual', 0):,.2f}"
                )
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_tiempos():
    """Prueba 10: KPI Tiempos de Ciclo"""
    print("\n[10] Probando tiempos de ciclo...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_tiempos_ciclo()
            if "error" not in resultado:
                print(f"[✓] Entregadas: {resultado.get('requisiciones_entregadas', 0)}")
                print(
                    f"[✓] Promedio: {resultado.get('tiempo_promedio_dias', 0):.1f} días"
                )
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_kpi_eficiencia():
    """Prueba 11: KPI Eficiencia de Usuarios"""
    print("\n[11] Probando eficiencia de usuarios...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_kpi_eficiencia_usuarios()
            if "error" not in resultado:
                print(f"[✓] Total usuarios: {resultado.get('total_usuarios', 0)}")
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_resumen_ejecutivo():
    """Prueba 12: Resumen Ejecutivo"""
    print("\n[12] Probando resumen ejecutivo completo...")
    try:
        app = create_app()
        with app.app_context():
            resultado = DashboardService.obtener_resumen_ejecutivo()
            if "error" not in resultado:
                componentes = [
                    "inventario",
                    "stock_bajo",
                    "requisiciones_estado",
                    "compras_estado",
                    "facturas_pendientes",
                ]
                for comp in componentes:
                    if comp in resultado:
                        print(f"[✓] {comp}")
                return True
            else:
                print(f"[✗] Error: {resultado}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def test_endpoints():
    """Prueba 13: Endpoints REST"""
    print("\n[13] Probando endpoints REST...")
    try:
        app = create_app()
        with app.test_client() as client:
            response = client.get("/api/dashboard/health")
            if response.status_code == 200:
                print(f"[✓] GET /api/dashboard/health: {response.status_code}")
                data = response.get_json()
                print(f"[✓] Status: {data.get('status')}")
                return True
            else:
                print(f"[✗] Status: {response.status_code}")
                return False
    except Exception as e:
        print(f"[✗] Error: {e}")
        return False


def main():
    print("=" * 60)
    print("SUITE DE PRUEBAS: DASHBOARD SERVICE - TASK 8")
    print("=" * 60)

    pruebas = [
        test_initialization,
        test_kpi_inventario,
        test_kpi_stock,
        test_kpi_requisiciones,
        test_kpi_flujo,
        test_kpi_compras,
        test_kpi_compras_estado,
        test_kpi_facturas,
        test_kpi_gastos,
        test_kpi_tiempos,
        test_kpi_eficiencia,
        test_resumen_ejecutivo,
        test_endpoints,
    ]

    resultados = []
    for prueba in pruebas:
        try:
            resultado = prueba()
            resultados.append((prueba.__name__, resultado))
        except Exception as e:
            print(f"\n[✗] Excepción: {e}")
            resultados.append((prueba.__name__, False))

    # Resumen
    print("\n" + "=" * 60)
    print("RESUMEN")
    print("=" * 60)

    exitosas = sum(1 for _, r in resultados if r)
    total = len(resultados)

    for nombre, resultado in resultados:
        estado = "[✓]" if resultado else "[✗]"
        print(f"{estado} {nombre}")

    print("-" * 60)
    porcentaje = (100 * exitosas) // total if total > 0 else 0
    print(f"Resultados: {exitosas}/{total} ({porcentaje}%)")
    print("=" * 60)

    return all(r for _, r in resultados)


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
