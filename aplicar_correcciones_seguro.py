#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Aplicar correcciones a requisiciones manejando conflictos de números
Estrategia: Cambiar a temporales primero, luego a finales
"""

import json
from pathlib import Path
from datetime import datetime
from src.models import db, Requisicion, Usuario


def aplicar_correcciones_seguro():
    """Aplica cambios de forma segura evitando conflictos UNIQUE"""

    cambios_file = "cambios_a_aplicar.json"

    if not Path(cambios_file).exists():
        print("ERROR: No se encontro " + cambios_file)
        return False

    # Cargar cambios
    with open(cambios_file, "r", encoding="utf-8") as f:
        cambios = json.load(f)

    print("INFO: Cargados " + str(len(cambios)) + " cambios")
    print("INFO: Aplicando cambios en FASE 1 (numeros temporales)...\n")

    # FASE 1: Cambiar a números temporales (para evitar conflictos)
    for idx, cambio in enumerate(cambios, 1):
        try:
            id_req = cambio.get("ID")
            numero_correcto = cambio.get("Número de Requisición CORRECTO")
            fecha_correcta = cambio.get("Fecha de Solicitud CORRECTO")
            nombre_correcto = cambio.get("Nombre del Solicitante CORRECTO")

            # Buscar requisición
            requisicion = Requisicion.query.get(id_req)
            if not requisicion:
                print("ERROR ID " + str(id_req) + ": No existe")
                continue

            # FASE 1: Asignar número temporal único (TEMP-ID)
            numero_temporal = "TEMP-" + str(id_req)
            if numero_temporal != requisicion.numero:
                requisicion.numero = numero_temporal
                db.session.flush()  # Validar antes de continuar

            if idx <= 3:
                print("OK ID " + str(id_req) + ": numero temporal asignado")

        except Exception as e:
            print("ERROR ID " + str(cambio.get("ID")) + ": " + str(e)[:50])
            db.session.rollback()
            return False

    try:
        db.session.commit()
        print("\nINFO: FASE 1 completada - Numeros temporales asignados")
    except Exception as e:
        print("ERROR: Fallo en FASE 1: " + str(e)[:100])
        db.session.rollback()
        return False

    # FASE 2: Cambiar a números finales correctos + fechas + solicitantes
    print("\nINFO: Aplicando cambios en FASE 2 (numeros finales)...\n")

    actualizados = 0
    for idx, cambio in enumerate(cambios, 1):
        try:
            id_req = cambio.get("ID")
            numero_correcto = cambio.get("Número de Requisición CORRECTO")
            fecha_correcta = cambio.get("Fecha de Solicitud CORRECTO")
            nombre_correcto = cambio.get("Nombre del Solicitante CORRECTO")

            requisicion = Requisicion.query.get(id_req)
            if not requisicion:
                continue

            # Cambiar número final
            if numero_correcto:
                requisicion.numero = numero_correcto
                actualizados += 1

            # Cambiar fecha
            if fecha_correcta:
                if isinstance(fecha_correcta, str):
                    fecha_correcta = datetime.fromisoformat(
                        fecha_correcta.replace("Z", "+00:00")
                    ).date()
                requisicion.fecha_solicitud = fecha_correcta

            # Cambiar solicitante
            if nombre_correcto:
                usuario = Usuario.query.filter_by(nombre=nombre_correcto).first()
                if usuario:
                    requisicion.solicitante_id = usuario.id

            if idx <= 3:
                print("OK ID " + str(id_req) + ": numero=" + str(numero_correcto)[:20])

            db.session.flush()

        except Exception as e:
            print("ERROR ID " + str(cambio.get("ID")) + ": " + str(e)[:50])
            db.session.rollback()
            return False

    try:
        db.session.commit()
        print(
            "\nINFO: FASE 2 completada - "
            + str(actualizados)
            + " requisiciones actualizadas"
        )
        print("EXITO: Todos los cambios aplicados exitosamente")
        return True
    except Exception as e:
        print("ERROR: Fallo en FASE 2: " + str(e)[:100])
        db.session.rollback()
        return False


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        resultado = aplicar_correcciones_seguro()
        exit(0 if resultado else 1)
