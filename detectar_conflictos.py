#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para detectar conflictos de números antes de aplicar cambios
"""

import json
from pathlib import Path
from src.models import db, Requisicion


def detectar_conflictos():
    """Detecta qué números están duplicados"""

    cambios_file = "cambios_a_aplicar.json"

    if not Path(cambios_file).exists():
        print(f"❌ No se encontró {cambios_file}")
        return False

    # Cargar cambios
    with open(cambios_file, "r", encoding="utf-8") as f:
        cambios = json.load(f)

    print("📋 Analizando conflictos de números...\n")

    # Obtener todos los números actuales en la BD
    numeros_bd = {}
    for req in Requisicion.query.all():
        numeros_bd[req.id] = req.numero

    print(f"✓ Total requisiciones en BD: {len(numeros_bd)}")
    print(f"✓ Total cambios a aplicar: {len(cambios)}\n")

    # Detectar conflictos
    conflictos = []
    cambios_validos = []

    for cambio in cambios:
        id_req = cambio.get("ID")
        numero_correcto = cambio.get("Número de Requisición CORRECTO")
        numero_actual_bd = numeros_bd.get(id_req)

        if numero_correcto == numero_actual_bd:
            # Ya está correcto
            continue

        # Verificar si el número correcto ya existe en OTRA requisición
        existe_en_otra = False
        otra_id = None
        for otro_id, otro_numero in numeros_bd.items():
            if otro_id != id_req and otro_numero == numero_correcto:
                existe_en_otra = True
                otra_id = otro_id
                break

        if existe_en_otra:
            conflictos.append(
                {
                    "id": id_req,
                    "numero_actual": numero_actual_bd,
                    "numero_correcto": numero_correcto,
                    "conflicto_con_id": otra_id,
                }
            )
        else:
            cambios_validos.append(
                {
                    "id": id_req,
                    "numero_actual": numero_actual_bd,
                    "numero_correcto": numero_correcto,
                }
            )

    # Reporte
    print("=" * 100)
    print(f"✓ CAMBIOS SIN CONFLICTO: {len(cambios_validos)}")
    print(f"❌ CAMBIOS CON CONFLICTO: {len(conflictos)}")
    print("=" * 100)

    if conflictos:
        print("\n⚠️  CONFLICTOS ENCONTRADOS (primeros 10):")
        for conflicto in conflictos[:10]:
            print(f"\nID {conflicto['id']}:")
            print(f"  Sistema actual: {conflicto['numero_actual']}")
            print(f"  Debe ser:       {conflicto['numero_correcto']}")
            print(
                f"  ❌ CONFLICTO: ID {conflicto['conflicto_con_id']} ya tiene ese número"
            )

    print(f"\n💡 Solución: Los números conflictivos necesitan coordinación especial")
    print(f"   Primero cambiaremos a números temporales, luego a los definitivos")

    return True


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        detectar_conflictos()
