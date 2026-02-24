#!/usr/bin/env python
"""
Script para corregir requisición REQ-190126-016
Los producto_ids están almacenados como strings vacíos y deben ser NULL
para que las relaciones de SQLAlchemy funcionen correctamente
"""

from app import db, create_app
from src.models.requisiciones import Requisicion, RequisicionDetalle

app = create_app()
app.app_context().push()

# Encontrar la requisición
req = Requisicion.query.filter_by(numero="REQ-190126-016").first()

if not req:
    print("❌ Requisición REQ-190126-016 no encontrada")
    exit(1)

print(f"✓ Encontrada requisición ID {req.id}")
print(f"  Total detalles: {len(req.detalles)}")

# Mostrar estado actual
print("\n📊 ESTADO ACTUAL:")
print("-" * 80)
empty_count = 0
for i, d in enumerate(req.detalles):
    if d.producto_id in [None, "", 0]:
        empty_count += 1
        print(f"  D{i}: id={d.id}, producto_id={repr(d.producto_id)} ❌")
    else:
        print(f"  D{i}: id={d.id}, producto_id={d.producto_id} ✓")

print(f"\nTotal con producto_id vacío: {empty_count}/{len(req.detalles)}")

if empty_count == 0:
    print("\n✓ No hay detalles con producto_id vacío")
    exit(0)

# Los detalles con producto_id vacío deberían ser eliminados
# porque no tienen producto asignado
print("\n⚠️  PROBLEMA DETECTADO:")
print("   Los detalles tienen producto_id vacío (string '')")
print("   Esto impide que carguen el producto correcto")

print("\n💡 SOLUCIÓN: Necesita que alguien reasigne los productos en los detalles")
print("   O puede usar un backup si tiene los datos originales")

# Ver si hay más requisiciones con este problema
print("\n🔍 VERIFICANDO OTRAS REQUISICIONES...")
from sqlalchemy import text

result = db.session.execute(
    text(
        """
    SELECT COUNT(DISTINCT requisicion_id) 
    FROM requisiciones_detalle 
    WHERE producto_id = '' OR producto_id IS NULL
"""
    )
)
other_bad_reqs = result.scalar()

if other_bad_reqs and other_bad_reqs > 0:
    print(f"⚠️  {other_bad_reqs} requisiciones más tienen problemas similares")
else:
    print("✓ No hay otras requisiciones con este problema")

print("\n" + "=" * 80)
print("RECOMENDACIÓN:")
print("Debe verificar cómo se creó esta requisición.")
print("Los producto_ids debieron haberse guardado como números INT, no como strings.")
