#!/usr/bin/env python
"""
Script de diagnóstico para encontrar conflictos @property vs db.Column
"""
import sys

sys.path.insert(0, "/root")

from src.models.usuarios import Usuario
from src.models.requisiciones import Entrega
from src.models.inventario import Producto
from src.models.compras import Proveedor


def check_property_conflicts(model_class):
    """Detectar @property que conflictúan con db.Column"""
    print(f"\n=== Revisando {model_class.__name__} ===")

    properties = set()
    columns = set()

    # Obtener todas las propiedades
    for attr_name in dir(model_class):
        attr = getattr(model_class, attr_name)
        if isinstance(attr, property):
            properties.add(attr_name)

    # Obtener todas las columnas
    if hasattr(model_class, "__table__"):
        for col in model_class.__table__.columns:
            columns.add(col.name)

    # Encontrar conflictos
    conflicts = properties & columns

    if conflicts:
        print(f"  CONFLICTOS ENCONTRADOS:")
        for conflict in sorted(conflicts):
            print(f"    - {conflict}: @property VS db.Column")
    else:
        print(
            f"  ✓ Sin conflictos. Properties: {len(properties)}, Columns: {len(columns)}"
        )

    return conflicts


# Verificar modelos principales
models = [Usuario, Entrega, Producto, Proveedor]
total_conflicts = 0

for model in models:
    conflicts = check_property_conflicts(model)
    total_conflicts += len(conflicts)

print(f"\n{'='*50}")
print(f"Total de conflictos encontrados: {total_conflicts}")
if total_conflicts > 0:
    print("ACCIÓN: Revisar y reemplazar @property con simple db.Column")
