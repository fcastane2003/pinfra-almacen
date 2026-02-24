#!/usr/bin/env python3
"""
Verificar importación del módulo inventario
"""

try:
    print("Importando src.routes.inventario...")
    from src.routes.inventario import inventario_bp

    print("✓ Importación exitosa")
    print(f"Blueprint: {inventario_bp}")
    print(f"Nombre: {inventario_bp.name}")
    print(f"URL Prefix: {inventario_bp.url_prefix}")

    # Listar rutas del blueprint
    print("\nRutas del blueprint:")
    for rule in inventario_bp.deferred_functions:
        print(f"  - {rule}")

except Exception as e:
    print(f"✗ Error en importación: {str(e)}")
    import traceback

    traceback.print_exc()
