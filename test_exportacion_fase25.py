#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test de Endpoints de Exportación - PDF y Excel con PINFRA Branding
Verifica que los servicios de exportación funcionen correctamente
"""

import sys
import os
from datetime import datetime

# Agregar directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def test_pdf_generator():
    """Test del generador PDF"""
    print("\n" + "=" * 60)
    print("TEST: PDF Generator Service")
    print("=" * 60)

    try:
        from src.services.pdf_generator import PINFRAPDFGenerator

        # Crear PDF de prueba
        test_file = "test_output/test_pinfra_branding.pdf"
        os.makedirs("test_output", exist_ok=True)

        gen = PINFRAPDFGenerator(test_file)

        # Agregar contenido
        gen.add_header(
            titulo="TEST: REPORTE DE PRUEBA",
            subtitulo="Almacén Digital PINFRA",
            fecha_reporte=datetime.now().strftime("%d de %B de %Y"),
            usuario="Test User",
        )

        gen.add_section("SECCIÓN DE PRUEBA")
        gen.add_text(
            "Este es un documento de prueba para validar el generador PDF con branding PINFRA."
        )
        gen.add_text(
            "Verifica que los colores corporativos y estilos se apliquen correctamente."
        )

        # Agregar tabla
        headers = ["SKU", "Producto", "Cantidad", "Precio", "Total"]
        data = [
            ["PROD-001", "Producto Test 1", "100", "$25.50", "$2,550.00"],
            ["PROD-002", "Producto Test 2", "50", "$150.00", "$7,500.00"],
        ]
        gen.add_table(data, headers=headers)

        gen.add_footer()
        result = gen.generate()

        print(f"✅ PDF generado exitosamente: {result}")
        print(f"   Tamaño: {os.path.getsize(test_file)} bytes")
        return True

    except Exception as e:
        print(f"❌ Error en PDF Generator: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_excel_generator():
    """Test del generador Excel"""
    print("\n" + "=" * 60)
    print("TEST: Excel Generator Service")
    print("=" * 60)

    try:
        from src.services.excel_generator import PINFRAExcelGenerator

        test_file = "test_output/test_pinfra_branding.xlsx"
        os.makedirs("test_output", exist_ok=True)

        gen = PINFRAExcelGenerator(test_file)

        # Agregar contenido
        gen.add_header(
            titulo="TEST: REPORTE DE PRUEBA",
            subtitulo="Almacén Digital PINFRA",
            fecha_reporte=datetime.now().strftime("%d de %B de %Y"),
            usuario="Test User",
        )

        gen.add_table_headers(["SKU", "Producto", "Cantidad", "Precio", "Total"])

        data = [
            ["PROD-001", "Producto Test 1", 100, 25.50, 2550.00],
            ["PROD-002", "Producto Test 2", 50, 150.00, 7500.00],
        ]

        gen.add_table_data(data, formats={4: "$#,##0.00", 5: "$#,##0.00"})

        gen.add_summary("TOTAL", 10050.00, format_type="currency")
        gen.add_footer()
        gen.set_column_widths([12, 30, 15, 12, 15])

        result = gen.generate()

        print(f"✅ Excel generado exitosamente: {result}")
        print(f"   Tamaño: {os.path.getsize(test_file)} bytes")
        return True

    except Exception as e:
        print(f"❌ Error en Excel Generator: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_flask_endpoints():
    """Test de los endpoints Flask de exportación"""
    print("\n" + "=" * 60)
    print("TEST: Flask Endpoints de Exportación")
    print("=" * 60)

    try:
        from app import create_app
        from src.models import db

        # Crear aplicación de prueba
        app = create_app("testing")

        with app.app_context():
            # Verificar que los blueprints están registrados
            endpoints = []
            for rule in app.url_map.iter_rules():
                if "exportacion" in str(rule):
                    endpoints.append(str(rule))

            print(f"✅ Endpoints registrados: {len(endpoints)}")
            for ep in sorted(endpoints):
                print(f"   - {ep}")

            if len(endpoints) > 0:
                return True
            else:
                print("⚠️  No se encontraron endpoints de exportación")
                return False

    except Exception as e:
        print(f"❌ Error en Flask endpoints: {e}")
        import traceback

        traceback.print_exc()
        return False


def test_imports():
    """Test de importaciones de servicios"""
    print("\n" + "=" * 60)
    print("TEST: Importaciones de Servicios")
    print("=" * 60)

    results = {
        "PDF Generator": False,
        "Excel Generator": False,
        "Exportacion Blueprint": False,
    }

    try:
        from src.services.pdf_generator import PINFRAPDFGenerator

        results["PDF Generator"] = True
        print("✅ PDF Generator importado correctamente")
    except Exception as e:
        print(f"❌ Error importando PDF Generator: {e}")

    try:
        from src.services.excel_generator import PINFRAExcelGenerator

        results["Excel Generator"] = True
        print("✅ Excel Generator importado correctamente")
    except Exception as e:
        print(f"❌ Error importando Excel Generator: {e}")

    try:
        from src.routes.exportacion import exportacion_bp

        results["Exportacion Blueprint"] = True
        print("✅ Blueprint de exportación importado correctamente")
    except Exception as e:
        print(f"❌ Error importando Blueprint: {e}")

    return all(results.values())


def main():
    """Ejecutar todos los tests"""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  TEST SUITE: FASE 2.5 - INTEGRACIÓN FLASK  ".center(58) + "║")
    print("║" + "  PDF y Excel con Branding PINFRA  ".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "=" * 58 + "╝")

    results = {}

    # 1. Test de importaciones
    results["Importaciones"] = test_imports()

    # 2. Test de PDF Generator
    results["PDF Generator"] = test_pdf_generator()

    # 3. Test de Excel Generator
    results["Excel Generator"] = test_excel_generator()

    # 4. Test de Flask Endpoints
    results["Flask Endpoints"] = test_flask_endpoints()

    # Resumen final
    print("\n" + "=" * 60)
    print("RESUMEN DE TESTS")
    print("=" * 60)

    for test_name, result in results.items():
        status = "✅ PASÓ" if result else "❌ FALLÓ"
        print(f"{test_name:.<40} {status}")

    print("=" * 60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    print(f"\nResultado Final: {passed}/{total} tests pasados")

    if passed == total:
        print("\n🎉 ¡TODOS LOS TESTS PASARON!")
        print("✅ Fase 2.5 lista para producción")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) fallido(s)")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
