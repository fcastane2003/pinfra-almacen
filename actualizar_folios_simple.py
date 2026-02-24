#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para actualizar los folios de requisiciones usando el contexto de Flask.
"""
import os
import sys
import openpyxl
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from src.models.requisiciones import Requisicion


def main():
    """Actualizar folios de requisiciones desde Excel."""

    app = create_app()

    with app.app_context():
        print("\n" + "=" * 80)
        print("ACTUALIZANDO FOLIOS DE REQUISICIONES")
        print("=" * 80 + "\n")

        excel_file = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REQ-PENDIENTES.xlsx"

        if not os.path.exists(excel_file):
            print("ERROR: Archivo no encontrado: " + excel_file)
            return

        try:
            wb = openpyxl.load_workbook(excel_file)
            ws = wb.active

            requisiciones_actualizadas = 0
            errores = 0

            for row_idx, row in enumerate(
                ws.iter_rows(min_row=2, values_only=True), start=2
            ):
                try:
                    # Estructura: [0]: indice, [1]: REQUISICION, [2]: FECHA
                    numero_req = row[1]
                    fecha_solicitud = row[2]

                    if not numero_req or not fecha_solicitud:
                        continue

                    numero_req = str(numero_req).strip()

                    if hasattr(fecha_solicitud, "date"):
                        fecha = fecha_solicitud.date()
                    else:
                        fecha = datetime.strptime(
                            str(fecha_solicitud), "%Y-%m-%d"
                        ).date()

                    # Buscar en BD
                    req = Requisicion.query.filter(
                        Requisicion.numero.like(f"{numero_req.split('-')[0]}%")
                    ).first()

                    if not req:
                        print("ADVERTENCIA: Requisicion no encontrada: " + numero_req)
                        continue

                    numero_secuencial = numero_req.split("-")[-1]
                    nuevo_folio = f"REQ-{fecha.strftime('%d%m%y')}-{numero_secuencial}"

                    if req.numero != nuevo_folio:
                        print("[ACTUALIZADO] " + req.numero + " -> " + nuevo_folio)
                        print("  Fecha: " + str(fecha))

                        req.numero = nuevo_folio
                        req.fecha_solicitud = fecha

                        requisiciones_actualizadas += 1

                except Exception as e:
                    print("ERROR en fila " + str(row_idx) + ": " + str(e))
                    errores += 1

            # Guardar cambios
            if requisiciones_actualizadas > 0:
                try:
                    db.session.commit()
                    print("\n" + "=" * 80)
                    print(
                        "RESULTADO: "
                        + str(requisiciones_actualizadas)
                        + " actualizadas, "
                        + str(errores)
                        + " errores"
                    )
                    print("=" * 80 + "\n")
                except Exception as e:
                    db.session.rollback()
                    print("\nERROR al guardar: " + str(e) + "\n")
            else:
                print("\nNO se actualizaron requisiciones")
                print("Errores: " + str(errores) + "\n")

        except Exception as e:
            print("ERROR al procesar Excel: " + str(e) + "\n")


if __name__ == "__main__":
    main()
