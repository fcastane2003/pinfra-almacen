#!/usr/bin/env python3
"""Script para verificar que los modelos se cargan sin errores"""

try:
    from src.models.compras import Proveedor, OrdenCompra

    print("✓ Modelos de compras importados correctamente")

    from src.models.usuarios import Usuario

    print("✓ Modelo de usuarios importado correctamente")

    print("\n✓ Todos los modelos se cargaron sin errores")
except Exception as e:
    print(f"✗ Error al importar modelos: {e}")
    import traceback

    traceback.print_exc()
