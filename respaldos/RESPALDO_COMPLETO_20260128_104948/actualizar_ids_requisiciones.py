#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para actualizar IDs de requisiciones según el mapeo del Excel
"""

import openpyxl
from app import app, db
from src.models.requisiciones import Requisicion


def main():
    # Leer el Excel
    print("[*] Leyendo archivo Excel...")
    wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
    ws = wb.active

    # Crear mapeo: new_id -> numero_correcto
    mapeo = {}
    for idx, row in enumerate(
        ws.iter_rows(min_row=2, max_row=131, values_only=True), 1
    ):
        id_num = row[0]  # Columna A (ID nuevo)
        numero_correcto = row[2]  # Columna C (Número CORRECTO)
        mapeo[id_num] = numero_correcto

    print(f"[OK] Mapeo cargado: {len(mapeo)} registros")

    # Procesar con la aplicación
    with app.app_context():
        print("\n[*] Analizando cambios necesarios...")

        cambios_necesarios = []

        for new_id in range(1, 131):
            numero_correcto = mapeo[new_id]
            req = (
                db.session.query(Requisicion)
                .filter(Requisicion.numero == numero_correcto)
                .first()
            )

            if req:
                if req.id != new_id:
                    cambios_necesarios.append(
                        {
                            "numero": numero_correcto,
                            "id_actual": req.id,
                            "id_nuevo": new_id,
                            "req_obj": req,
                        }
                    )
            else:
                print(f"[!] No encontrada requisicion: {numero_correcto}")

        print(f"[OK] Cambios detectados: {len(cambios_necesarios)}")

        if len(cambios_necesarios) > 0:
            print("\n" + "=" * 70)
            print("PRIMEROS 5 CAMBIOS:")
            print("=" * 70)
            for cambio in cambios_necesarios[:5]:
                print(
                    f"  {cambio['numero']}: ID {cambio['id_actual']} --> {cambio['id_nuevo']}"
                )

            print("\n" + "=" * 70)
            print("ULTIMOS 5 CAMBIOS:")
            print("=" * 70)
            for cambio in cambios_necesarios[-5:]:
                print(
                    f"  {cambio['numero']}: ID {cambio['id_actual']} --> {cambio['id_nuevo']}"
                )

            print("\n" + "=" * 70)
            print("[*] APLICANDO CAMBIOS A LA BASE DE DATOS...")
            print("=" * 70)

            # Actualizar IDs
            actualizadas = 0
            for cambio in cambios_necesarios:
                try:
                    cambio["req_obj"].id = cambio["id_nuevo"]
                    actualizadas += 1
                    if actualizadas % 20 == 0:
                        print(
                            f"  [+] {actualizadas}/{len(cambios_necesarios)} registros procesados..."
                        )
                except Exception as e:
                    print(f"  [ERROR] Actualizando {cambio['numero']}: {e}")

            # Hacer commit
            try:
                db.session.commit()
                print(
                    f"\n[OK] EXITO! {actualizadas} requisiciones actualizadas correctamente"
                )
            except Exception as e:
                db.session.rollback()
                print(f"\n[ERROR] En el commit: {e}")
                return False
        else:
            print("\n[OK] Todas las requisiciones ya tienen los IDs correctos")

        # Verificar resultado
        print("\n" + "=" * 70)
        print("VERIFICACION FINAL:")
        print("=" * 70)

        total = db.session.query(Requisicion).count()
        print(f"Total de requisiciones: {total}")

        # Ultimas 5 en orden DESC
        print("\nUltimas 5 (orden DESC por ID):")
        ultimas = (
            db.session.query(Requisicion).order_by(Requisicion.id.desc()).limit(5).all()
        )
        for req in ultimas:
            print(f"  ID {req.id:3d} | {req.numero}")

        # Primeras 5 en orden ASC
        print("\nPrimeras 5 (orden ASC por ID):")
        primeras = (
            db.session.query(Requisicion).order_by(Requisicion.id.asc()).limit(5).all()
        )
        for req in primeras:
            print(f"  ID {req.id:3d} | {req.numero}")


if __name__ == "__main__":
    main()
