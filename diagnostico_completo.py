#!/usr/bin/env python3
"""
DIAGNÓSTICO COMPLETO DEL SISTEMA
Verifica integridad de todos los módulos y componentes
"""

import sys
import json
from pathlib import Path
from datetime import datetime


def print_section(title, level=1):
    """Imprime encabezado de sección"""
    if level == 1:
        print(f"\n{'='*70}")
        print(f"  {title}")
        print(f"{'='*70}\n")
    elif level == 2:
        print(f"\n{title}")
        print(f"{'-'*70}")


def check_imports():
    """Verifica que todas las importaciones necesarias funcionen"""
    print_section("1. VERIFICACIÓN DE IMPORTACIONES")

    imports_check = {
        "Flask": "from flask import Flask",
        "SQLAlchemy": "from flask_sqlalchemy import SQLAlchemy",
        "JWT": "from flask_jwt_extended import JWTManager",
        "CORS": "from flask_cors import CORS",
        "Python": f"Python {sys.version.split()[0]}",
    }

    all_ok = True
    for name, import_stmt in imports_check.items():
        try:
            if "Python" not in name:
                exec(import_stmt)
            print(f"  ✓ {name}")
        except Exception as e:
            print(f"  ❌ {name}: {e}")
            all_ok = False

    return all_ok


def check_database():
    """Verifica la BD y sus tablas"""
    print_section("2. VERIFICACIÓN DE BASE DE DATOS")

    try:
        from app import app, db
        from src.models.requisicion import Requisicion
        from src.models.orden_compra import OrdenCompra
        from src.models.factura import Factura
        from src.models.producto import Producto
        from src.models.usuario import Usuario
        from src.models.proveedor import Proveedor
        from src.models.inventario import Inventario

        with app.app_context():
            # Inspeccionar motor
            from sqlalchemy import inspect

            inspector = inspect(db.engine)
            tables = inspector.get_table_names()

            print(f"  ✓ BD conectada")
            print(f"  ✓ Total de tablas: {len(tables)}")

            # Contar registros principales
            counts = {
                "Requisiciones": Requisicion.query.count(),
                "Órdenes Compra": OrdenCompra.query.count(),
                "Facturas": Factura.query.count(),
                "Productos": Producto.query.count(),
                "Usuarios": Usuario.query.count(),
                "Proveedores": Proveedor.query.count(),
                "Registros Inventario": Inventario.query.count(),
            }

            print(f"\n  📊 REGISTROS POR TABLA:")
            total = 0
            for label, count in counts.items():
                print(f"    • {label:25} {count:6}")
                total += count
            print(f"    {'-'*40}")
            print(f"    • {'TOTAL':25} {total:6}")

            # Verificar integridad
            print(f"\n  🔍 VERIFICACIÓN DE INTEGRIDAD:")

            # Productos sin stock
            sin_stock = Producto.query.filter(Producto.stock_actual == 0).count()
            print(f"    • Productos sin stock: {sin_stock}")

            # Usuarios activos
            activos = Usuario.query.filter(Usuario.activo == True).count()
            print(f"    • Usuarios activos: {activos}")

            # Proveedores activos
            prov_activos = Proveedor.query.filter(Proveedor.activo == True).count()
            print(f"    • Proveedores activos: {prov_activos}")

            return True, len(tables), total

    except Exception as e:
        print(f"  ❌ Error en BD: {e}")
        import traceback

        traceback.print_exc()
        return False, 0, 0


def check_models():
    """Verifica que todos los modelos existan y sean accesibles"""
    print_section("3. VERIFICACIÓN DE MODELOS")

    required_models = [
        ("Usuario", "src.models.usuario"),
        ("Requisicion", "src.models.requisicion"),
        ("OrdenCompra", "src.models.orden_compra"),
        ("Factura", "src.models.factura"),
        ("Producto", "src.models.producto"),
        ("Proveedor", "src.models.proveedor"),
        ("Inventario", "src.models.inventario"),
        ("Rol", "src.models.rol"),
        ("Area", "src.models.area"),
        ("Turno", "src.models.turno"),
    ]

    all_ok = True
    for model_name, module_path in required_models:
        try:
            parts = module_path.split(".")
            module = __import__(module_path, fromlist=[model_name])
            model_class = getattr(module, model_name)
            print(f"  ✓ {model_name:20} ({module_path})")
        except Exception as e:
            print(f"  ❌ {model_name:20} - {e}")
            all_ok = False

    return all_ok


def check_routes():
    """Verifica que todas las rutas estén registradas"""
    print_section("4. VERIFICACIÓN DE RUTAS")

    try:
        from app import app

        blueprints = {
            "auth": "Autenticación",
            "requisiciones": "Requisiciones",
            "compras": "Compras",
            "inventario": "Inventario",
            "productos": "Productos",
            "proveedores": "Proveedores",
            "usuarios": "Usuarios",
            "reportes": "Reportes",
        }

        registered = {bp.name: bp for bp in app.blueprints.values()}

        print(f"  ✓ Total de blueprints: {len(app.blueprints)}\n")

        all_ok = True
        for blueprint_key, description in blueprints.items():
            if blueprint_key in registered or any(
                blueprint_key in name for name in registered.keys()
            ):
                print(f"    ✓ {description:20} ({blueprint_key})")
            else:
                print(f"    ⚠️  {description:20} (no encontrado)")
                all_ok = False

        # Contar rutas
        routes = {}
        for rule in app.url_map.iter_rules():
            if rule.endpoint != "static":
                method = ", ".join(rule.methods - {"HEAD", "OPTIONS"})
                path = str(rule)
                if path not in routes:
                    routes[path] = []
                routes[path].append(method)

        print(f"\n  📍 TOTAL DE ENDPOINTS: {len(routes)}")

        return all_ok, len(routes)

    except Exception as e:
        print(f"  ❌ Error verificando rutas: {e}")
        return False, 0


def check_modules_detailed():
    """Análisis detallado de cada módulo"""
    print_section("5. ANÁLISIS DETALLADO POR MÓDULO")

    from app import app, db
    from src.models.requisicion import Requisicion
    from src.models.orden_compra import OrdenCompra
    from src.models.factura import Factura
    from src.models.producto import Producto
    from src.models.inventario import Inventario
    from src.models.proveedor import Proveedor

    modules_status = {}

    with app.app_context():
        # INVENTARIO
        print_section("INVENTARIO", level=2)
        try:
            prod_count = Producto.query.count()
            inv_count = Inventario.query.count()
            low_stock = Producto.query.filter(
                Producto.stock_actual <= Producto.stock_minimo
            ).count()

            print(f"  ✓ Productos registrados: {prod_count}")
            print(f"  ✓ Movimientos de inventario: {inv_count}")
            print(f"  ⚠️  Productos con stock bajo: {low_stock}")
            modules_status["INVENTARIO"] = "OK"
        except Exception as e:
            print(f"  ❌ Error: {e}")
            modules_status["INVENTARIO"] = "ERROR"

        # REQUISICIONES
        print_section("REQUISICIONES", level=2)
        try:
            req_count = Requisicion.query.count()
            req_pendientes = Requisicion.query.filter(
                Requisicion.estado == "pendiente"
            ).count()
            req_aprobadas = Requisicion.query.filter(
                Requisicion.estado == "aprobada"
            ).count()

            print(f"  ✓ Total de requisiciones: {req_count}")
            print(f"  ⏳ Pendientes: {req_pendientes}")
            print(f"  ✅ Aprobadas: {req_aprobadas}")
            modules_status["REQUISICIONES"] = "OK"
        except Exception as e:
            print(f"  ❌ Error: {e}")
            modules_status["REQUISICIONES"] = "ERROR"

        # COMPRAS
        print_section("COMPRAS", level=2)
        try:
            oc_count = OrdenCompra.query.count()
            oc_pendientes = OrdenCompra.query.filter(
                OrdenCompra.estado == "pendiente"
            ).count()
            fac_count = Factura.query.count()

            print(f"  ✓ Órdenes de compra: {oc_count}")
            print(f"  ⏳ Pendientes de recibir: {oc_pendientes}")
            print(f"  ✓ Facturas registradas: {fac_count}")
            modules_status["COMPRAS"] = "OK"
        except Exception as e:
            print(f"  ❌ Error: {e}")
            modules_status["COMPRAS"] = "ERROR"

        # PROVEEDORES
        print_section("PROVEEDORES", level=2)
        try:
            prov_count = Proveedor.query.count()
            prov_activos = Proveedor.query.filter(Proveedor.activo == True).count()

            print(f"  ✓ Total de proveedores: {prov_count}")
            print(f"  ✓ Proveedores activos: {prov_activos}")
            modules_status["PROVEEDORES"] = "OK"
        except Exception as e:
            print(f"  ❌ Error: {e}")
            modules_status["PROVEEDORES"] = "ERROR"

    return modules_status


def check_api_health():
    """Verifica endpoints clave"""
    print_section("6. VERIFICACIÓN DE ENDPOINTS")

    try:
        import requests
        from app import app

        # Iniciar servidor en background sería complejo
        # Solo verificamos que los endpoints estén definidos

        key_endpoints = [
            ("/health", "GET"),
            ("/api/auth/login", "POST"),
            ("/api/requisiciones", "GET"),
            ("/api/compras/ordenes", "GET"),
            ("/api/compras/facturas", "GET"),
            ("/api/inventario", "GET"),
            ("/api/productos", "GET"),
            ("/api/proveedores", "GET"),
            ("/api/usuarios", "GET"),
            ("/api/reportes", "GET"),
        ]

        print(f"  Verificando endpoints definidos...\n")

        found = 0
        for endpoint, method in key_endpoints:
            try:
                # Buscar en url_map
                for rule in app.url_map.iter_rules():
                    if rule.rule == endpoint and method in rule.methods:
                        print(f"    ✓ {method:6} {endpoint}")
                        found += 1
                        break
            except:
                pass

        print(f"\n  ✓ Endpoints verificados: {found}/{len(key_endpoints)}")
        return found == len(key_endpoints)

    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def generate_report():
    """Genera reporte final"""
    print_section("REPORTE FINAL", level=1)

    results = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "importaciones": check_imports(),
    }

    db_ok, tables, total_records = check_database()
    results["database"] = {
        "ok": db_ok,
        "tables": tables,
        "total_records": total_records,
    }

    results["models"] = check_models()

    routes_ok, endpoint_count = check_routes()
    results["routes"] = {"ok": routes_ok, "endpoints": endpoint_count}

    modules_status = check_modules_detailed()
    results["modules"] = modules_status

    results["api_health"] = check_api_health()

    # Resumen final
    print_section("RESUMEN DE DIAGNÓSTICO", level=1)

    all_modules_ok = all(v == "OK" for v in modules_status.values())

    print("\n📊 ESTADO POR COMPONENTE:\n")
    print(f"  Importaciones:      {'✓ OK' if results['importaciones'] else '❌ ERROR'}")
    print(f"  Base de Datos:      {'✓ OK' if db_ok else '❌ ERROR'}")
    print(f"  Modelos:            {'✓ OK' if results['models'] else '❌ ERROR'}")
    print(f"  Rutas/Blueprints:   {'✓ OK' if routes_ok else '❌ ERROR'}")
    print(f"  API Endpoints:      {'✓ OK' if results['api_health'] else '❌ ERROR'}")

    print(f"\n📦 MÓDULOS:\n")
    for module, status in modules_status.items():
        icon = "✓" if status == "OK" else "❌"
        print(f"  {icon} {module:20} {status}")

    print(f"\n📈 ESTADÍSTICAS:\n")
    print(f"  • Tablas en BD:         {tables}")
    print(f"  • Total de registros:   {total_records:,}")
    print(f"  • Endpoints activos:    {endpoint_count}")

    print("\n" + "=" * 70)
    if all_modules_ok and db_ok and routes_ok:
        print("  ✅ SISTEMA COMPLETAMENTE OPERACIONAL - LISTO PARA MEJORAS")
    else:
        print("  ⚠️  ALGUNOS PROBLEMAS DETECTADOS - REVISAR ARRIBA")
    print("=" * 70 + "\n")

    return results


if __name__ == "__main__":
    try:
        print("\n" + "=" * 70)
        print("DIAGNÓSTICO COMPLETO DEL SISTEMA")
        print("Almacén - Inventario PINFRA")
        print("=" * 70)

        results = generate_report()

        # Guardar reporte
        report_file = Path("diagnostico_resultado.json")
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        print(f"📄 Reporte guardado en: {report_file}\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Diagnóstico interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ ERROR EN DIAGNÓSTICO: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
