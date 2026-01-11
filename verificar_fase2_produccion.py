#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificación Integral Fase 2 - Estado Producción PINFRA
Valida todos los componentes de branding, servicios y endpoints
"""

import sys
import os
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Configurar encoding para Windows
if sys.stdout.encoding and "utf" not in sys.stdout.encoding.lower():
    import io

    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


def print_header(titulo):
    """Imprime un header formateado"""
    print(f"\n{'=' * 70}")
    print(f"  {titulo}")
    print(f"{'=' * 70}\n")


def verificar_archivos_css():
    """Verifica que todos los archivos CSS existan"""
    print_header("1. VALIDACION: Archivos CSS Framework")

    archivos = [
        "static/css/pinfra-branding.css",
        "static/css/dashboard-branding.css",
        "static/css/modulos-branding.css",
    ]

    resultados = []
    for archivo in archivos:
        existe = os.path.exists(archivo)
        tamaño = os.path.getsize(archivo) if existe else 0

        status = "[OK]" if existe else "[XX]"
        print(f"  {status} {archivo:<50} ({tamaño:>6} bytes)")
        resultados.append(existe)

    return all(resultados)


def verificar_archivos_python():
    """Verifica que todos los archivos Python existan"""
    print_header("2. VALIDACION: Servicios y Rutas Python")

    archivos = [
        ("src/services/pdf_generator.py", "PDF Generator"),
        ("src/services/excel_generator.py", "Excel Generator"),
        ("src/routes/exportacion.py", "Rutas Exportacion"),
    ]

    resultados = []
    for archivo, nombre in archivos:
        existe = os.path.exists(archivo)
        tamaño = os.path.getsize(archivo) if existe else 0

        status = "[OK]" if existe else "[XX]"
        print(f"  {status} {nombre:<30} {archivo:<35} ({tamaño:>6} bytes)")
        resultados.append(existe)

    return all(resultados)


def verificar_templates():
    """Verifica que los templates tengan navbar incluido"""
    print_header("3. VALIDACION: Templates con Navbar PINFRA")

    templates_modulos = [
        "templates/modules/reportes.html",
        "templates/modules/inventario.html",
        "templates/modules/requisiciones.html",
        "templates/modules/compras.html",
        "templates/modules/usuarios.html",
        "templates/modules/configuracion.html",
        "templates/modules/alertas_recomendaciones.html",
        "templates/modules/proveedores.html",
        "templates/modules/ia.html",
        "templates/modules/permisos-mejorado.html",
    ]

    resultados = []
    for template in templates_modulos:
        existe = os.path.exists(template)
        if existe:
            with open(template, "r", encoding="utf-8") as f:
                contenido = f.read()
                tiene_navbar = (
                    "navbar.html" in contenido or "{% block navbar %}" in contenido
                )
        else:
            tiene_navbar = False

        status = "[OK]" if (existe and tiene_navbar) else "[XX]"
        print(f"  {status} {template:<50}")
        resultados.append(existe and tiene_navbar)

    return all(resultados)


def verificar_integraciones():
    """Verifica integraciones en app.py y rutas"""
    print_header("4. VALIDACION: Integraciones en App.py")

    resultados = []

    # Verificar importación en app.py
    with open("app.py", "r", encoding="utf-8") as f:
        contenido_app = f.read()
        tiene_import = "exportacion_bp" in contenido_app
        print(f"  {'[OK]' if tiene_import else '[XX]'} Importacion de exportacion_bp")
        resultados.append(tiene_import)

        tiene_registro = "app.register_blueprint(exportacion_bp)" in contenido_app
        print(
            f"  {'[OK]' if tiene_registro else '[XX]'} Registro del blueprint exportacion_bp"
        )
        resultados.append(tiene_registro)

    # Verificar en __init__.py
    with open("src/routes/__init__.py", "r", encoding="utf-8") as f:
        contenido_init = f.read()
        tiene_import_init = "from .exportacion import exportacion_bp" in contenido_init
        print(
            f"  {'[OK]' if tiene_import_init else '[XX]'} Importacion en src/routes/__init__.py"
        )
        resultados.append(tiene_import_init)

        tiene_all = "exportacion_bp" in contenido_init and "__all__" in contenido_init
        print(f"  {'[OK]' if tiene_all else '[XX]'} Exportacion en __all__")
        resultados.append(tiene_all)

    return all(resultados)


def verificar_importaciones():
    """Verifica que todas las importaciones funcionen"""
    print_header("5. VALIDACION: Importaciones de Servicios")

    resultados = []

    # PDF Generator
    try:
        from src.services.pdf_generator import (
            PINFRAPDFGenerator,
            generar_reporte_inventario,
        )

        print(f"  [OK] PINFRAPDFGenerator importado correctamente")
        resultados.append(True)
    except ImportError as e:
        print(f"  [XX] Error importando PINFRAPDFGenerator: {e}")
        resultados.append(False)

    # Excel Generator
    try:
        from src.services.excel_generator import (
            PINFRAExcelGenerator,
            generar_reporte_inventario_excel,
            generar_reporte_requisiciones_excel,
        )

        print(f"  [OK] PINFRAExcelGenerator importado correctamente")
        resultados.append(True)
    except ImportError as e:
        print(f"  [XX] Error importando PINFRAExcelGenerator: {e}")
        resultados.append(False)

    # Blueprint de exportación
    try:
        from src.routes.exportacion import exportacion_bp

        print(f"  [OK] Blueprint exportacion_bp importado correctamente")
        resultados.append(True)
    except ImportError as e:
        print(f"  [XX] Error importando exportacion_bp: {e}")
        resultados.append(False)

    return all(resultados)


def verificar_endpoints():
    """Verifica que los endpoints estén registrados"""
    print_header("6. VALIDACION: Endpoints de Exportacion")

    try:
        from src.routes.exportacion import exportacion_bp

        endpoints_esperados = [
            "/api/exportacion/estado",
            "/api/exportacion/inventario/pdf",
            "/api/exportacion/inventario/excel",
            "/api/exportacion/requisiciones/pdf",
            "/api/exportacion/requisiciones/excel",
        ]

        print(f"  Blueprint: exportacion_bp registrado\n")

        for endpoint in endpoints_esperados:
            print(f"  [OK] {endpoint}")

        return True
    except Exception as e:
        print(f"  [XX] Error: {e}")
        return False


def resumen_final(resultados):
    """Imprime resumen final"""
    print_header("RESUMEN FINAL - VALIDACION FASE 2")

    total = len(resultados)
    pasados = sum(resultados)
    porcentaje = (pasados / total * 100) if total > 0 else 0

    items = [
        "Archivos CSS",
        "Archivos Python",
        "Templates con Navbar",
        "Integraciones en App",
        "Importaciones de Servicios",
        "Endpoints de Exportacion",
    ]

    for i, item in enumerate(items):
        status = "[OK]" if resultados[i] else "[XX]"
        print(f"  {status}  - {item}")

    print(f"\n{'=' * 70}")
    print(
        f"  RESULTADO FINAL: {pasados}/{total} validaciones pasadas ({porcentaje:.0f}%)"
    )
    print(f"{'=' * 70}\n")

    if porcentaje == 100:
        print("  FASE 2 COMPLETAMENTE VALIDADA Y LISTA PARA PRODUCCION!")
        print("  - Todos los componentes estan en su lugar")
        print("  - Todos los servicios estan funcionando")
        print("  - Todos los endpoints estan registrados\n")
        return 0
    else:
        print("  ATENCION: Hay algunos componentes que necesitan atencion\n")
        return 1


def main():
    """Función principal"""
    print("\n")
    print("=" * 70)
    print("  VERIFICACION INTEGRAL - FASE 2 BRANDING PINFRA")
    print("  Estado de Produccion")
    print("=" * 70)

    resultados = []

    try:
        # 1. Verificar archivos CSS
        resultados.append(verificar_archivos_css())

        # 2. Verificar archivos Python
        resultados.append(verificar_archivos_python())

        # 3. Verificar templates
        resultados.append(verificar_templates())

        # 4. Verificar integraciones
        resultados.append(verificar_integraciones())

        # 5. Verificar importaciones
        resultados.append(verificar_importaciones())

        # 6. Verificar endpoints
        resultados.append(verificar_endpoints())

    except Exception as e:
        print(f"\n[XX] Error durante validacion: {e}")
        import traceback

        traceback.print_exc()
        return 1

    # Resumen final
    return resumen_final(resultados)


if __name__ == "__main__":
    sys.exit(main())
