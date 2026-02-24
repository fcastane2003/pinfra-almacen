#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para aplicar correcciones a requisiciones desde Excel

IMPORTANTE:
- Solo aplica valores de columnas "CORRECTO"
- No modifica ID
- Muestra preview antes de aplicar
"""

import json
from pathlib import Path
from datetime import datetime
from src.models import db, Requisicion, Usuario


def aplicar_correcciones():
    """Lee cambios desde JSON y aplica a la base de datos"""

    cambios_file = "cambios_a_aplicar.json"

    if not Path(cambios_file).exists():
        print(f"❌ Error: No se encontró {cambios_file}")
        print("   Primero ejecuta: python leer_correcciones_simple.py")
        return False

    # Cargar cambios
    with open(cambios_file, "r", encoding="utf-8") as f:
        cambios = json.load(f)

    print(f"✓ Cargados {len(cambios)} cambios desde {cambios_file}\n")

    # Estadísticas
    stats = {"procesados": 0, "actualizados": 0, "errores": 0, "errores_detalles": []}

    print("🔄 Aplicando cambios a la base de datos...")
    print("-" * 100)

    for idx, cambio in enumerate(cambios, 1):
        try:
            id_req = cambio.get("ID")
            numero_correcto = cambio.get("Número de Requisición CORRECTO")
            fecha_correcta = cambio.get("Fecha de Solicitud CORRECTO")
            nombre_correcto = cambio.get("Nombre del Solicitante CORRECTO")

            # Buscar requisición
            requisicion = Requisicion.query.get(id_req)
            if not requisicion:
                raise ValueError(f"No existe requisición con ID {id_req}")

            cambios_realizados = False
            cambios_en_fila = []

            # Actualizar número
            if numero_correcto and numero_correcto != requisicion.numero:
                requisicion.numero = numero_correcto
                cambios_realizados = True
                cambios_en_fila.append(
                    f"Número: {requisicion.numero} → {numero_correcto}"
                )

            # Actualizar fecha
            if fecha_correcta:
                # Convertir string a datetime si es necesario
                if isinstance(fecha_correcta, str):
                    fecha_correcta = datetime.fromisoformat(
                        fecha_correcta.replace("Z", "+00:00")
                    ).date()

                if fecha_correcta != requisicion.fecha_solicitud:
                    requisicion.fecha_solicitud = fecha_correcta
                    cambios_realizados = True
                    cambios_en_fila.append(
                        f"Fecha: {requisicion.fecha_solicitud} → {fecha_correcta}"
                    )

            # Actualizar solicitante
            if nombre_correcto:
                # Buscar usuario por nombre
                usuario = Usuario.query.filter_by(nombre=nombre_correcto).first()
                if not usuario:
                    raise ValueError(f"Usuario '{nombre_correcto}' no existe en la BD")

                if usuario.id != requisicion.solicitante_id:
                    requisicion.solicitante_id = usuario.id
                    cambios_realizados = True
                    cambios_en_fila.append(
                        f"Solicitante: {requisicion.solicitante.nombre if requisicion.solicitante else 'N/A'} → {nombre_correcto}"
                    )

            if cambios_realizados:
                stats["actualizados"] += 1
                if idx <= 5:  # Mostrar primeros 5
                    print(f"✓ ID {id_req}: {' | '.join(cambios_en_fila)}")

            stats["procesados"] += 1

        except Exception as e:
            stats["errores"] += 1
            stats["errores_detalles"].append({"id": cambio.get("ID"), "error": str(e)})
            if len(stats["errores_detalles"]) <= 3:
                print(f"❌ ID {cambio.get('ID')}: {str(e)}")

    print("-" * 100)

    # Resumen
    print(f"\n📊 RESUMEN:")
    print(f"  ✓ Procesados: {stats['procesados']}/{len(cambios)}")
    print(f"  ✓ Actualizados: {stats['actualizados']}")
    print(f"  ❌ Errores: {stats['errores']}")

    if stats["errores"] > 0:
        print(f"\n⚠️  Primeros errores encontrados:")
        for err in stats["errores_detalles"][:5]:
            print(f"  - ID {err['id']}: {err['error']}")

    # Confirmación antes de commit
    if stats["actualizados"] > 0:
        print(f"\n⚠️  Se van a guardar {stats['actualizados']} cambios en la BD")
        response = input("\n¿Confirmar cambios? (s/n): ").strip().lower()

        if response == "s":
            try:
                db.session.commit()
                print("\n✅ Cambios guardados exitosamente en la BD")
                return True
            except Exception as e:
                db.session.rollback()
                print(f"\n❌ Error al guardar: {str(e)}")
                return False
        else:
            db.session.rollback()
            print("\n❌ Operación cancelada. No se guardaron cambios.")
            return False
    else:
        print("\n✓ No hay cambios que aplicar")
        return True


if __name__ == "__main__":
    from app import create_app

    # Crear contexto de aplicación Flask
    app = create_app()
    with app.app_context():
        resultado = aplicar_correcciones()
        exit(0 if resultado else 1)
