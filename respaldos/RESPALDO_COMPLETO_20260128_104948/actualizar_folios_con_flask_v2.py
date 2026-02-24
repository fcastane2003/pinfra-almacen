#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para actualizar los folios de requisiciones usando el contexto de Flask.
Esto asegura que los cambios se guarden en la BD que Flask usa.
"""
import os
import sys
import openpyxl
from datetime import datetime

# Agregar la ruta del proyecto al path
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from src.models.requisiciones import Requisicion


def main():
    """Actualizar folios de requisiciones desde Excel."""

    app = create_app()

    with app.app_context():
        print("\n" + "=" * 80)
        print("CORRIGIENDO FOLIOS DIRECTAMENTE EN LA BD DEL FLASK")
        print("=" * 80 + "\n")

        # Cargar datos del Excel
        excel_file = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REQ-PENDIENTES.xlsx"

        if not os.path.exists(excel_file):
            print(f"❌ Archivo no encontrado: {excel_file}")
            return

        try:
            wb = openpyxl.load_workbook(excel_file)
            ws = wb.active

            requisiciones_actualizadas = 0
            errores = 0

            # Procesar cada fila
            for row_idx, row in enumerate(
                ws.iter_rows(min_row=2, values_only=True), start=2
            ):
                try:
                    # Estructura del Excel (en values_only):
                    # [0]: Índice, [1]: REQUISICIÓN, [2]: FECHA, ...
                    numero_req = row[1]  # Columna B (índice 1) - REQUISICIÓN
                    fecha_solicitud = row[2]  # Columna C (índice 2) - FECHA

                    if not numero_req or not fecha_solicitud:
                        continue

                    # Convertir a string si es necesario
                    numero_req = str(numero_req).strip()

                    # Si es datetime, convertir a fecha
                    if hasattr(fecha_solicitud, "date"):
                        fecha = fecha_solicitud.date()
                    else:
                        # Intentar parsear como string
                        fecha = datetime.strptime(
                            str(fecha_solicitud), "%Y-%m-%d"
                        ).date()

                    # Buscar la requisición en BD
                    req = Requisicion.query.filter(
                        Requisicion.numero.like(f"{numero_req.split('-')[0]}%")
                    ).first()

                    if not req:
                        print(f"⚠️  Requisición no encontrada: {numero_req}")
                        continue

                    # Generar nuevo folio: REQ-DDMMAA-NNN
                    numero_secuencial = numero_req.split("-")[-1]
                    nuevo_folio = f"REQ-{fecha.strftime('%d%m%y')}-{numero_secuencial}"

                    # Solo actualizar si es diferente
                    if req.numero != nuevo_folio:
                        print(f"[ACTUALIZADO] {req.numero} → {nuevo_folio}")
                        print(f"  Fecha: {fecha}")

                        req.numero = nuevo_folio
                        req.fecha_solicitud = fecha

                        requisiciones_actualizadas += 1

                except Exception as e:
                    print(f"❌ Error procesando fila {row_idx}: {str(e)}")
                    errores += 1

            # Guardar cambios en BD
            if requisiciones_actualizadas > 0:
                try:
                    db.session.commit()
                    print(f"\n{'='*80}")
                    print(f"✅ {requisiciones_actualizadas} requisiciones actualizadas")
                    print(f"❌ {errores} errores")
                    print(f"{'='*80}\n")
                except Exception as e:
                    db.session.rollback()
                    print(f"\n❌ Error al guardar cambios: {str(e)}\n")
            else:
                print(f"\n{'='*80}")
                print(f"⚠️  No se actualizaron requisiciones")
                print(f"❌ {errores} errores")
                print(f"{'='*80}\n")

        except Exception as e:
            print(f"❌ Error al procesar Excel: {str(e)}\n")


if __name__ == "__main__":
    main()
