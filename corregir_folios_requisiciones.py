#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para corregir los folios de requisiciones con la nomenclatura correcta REQ-DDMMAA-NNN
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from src.models import Requisicion
from openpyxl import load_workbook
from datetime import datetime

# Crear la aplicación
app = create_app()


def corregir_folios():
    with app.app_context():
        # Leer el archivo Excel
        excel_path = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REQ-PENDIENTES.xlsx"

        try:
            wb = load_workbook(excel_path)
            ws = wb.active

            print("=" * 80)
            print("CORRIGIENDO FOLIOS DE REQUISICIONES (REQ-DDMMAA-NNN)")
            print("=" * 80)

            actualizadas = 0
            errores = 0

            # Leer desde fila 2 (saltar encabezados)
            for row in ws.iter_rows(min_row=2, values_only=False):
                numero_col = row[0]
                requisicion_col = row[1]
                fecha_col = row[2]

                numero = numero_col.value
                numero_req_actual = requisicion_col.value
                fecha = fecha_col.value

                if not numero_req_actual or not fecha:
                    continue

                try:
                    # Buscar la requisición en la BD
                    req = Requisicion.query.filter_by(numero=numero_req_actual).first()

                    if not req:
                        print(f"[ERROR] {numero_req_actual} - No encontrada en BD")
                        errores += 1
                        continue

                    # Convertir fecha si es necesario
                    if isinstance(fecha, datetime):
                        fecha_solicitud = fecha.date()
                    else:
                        fecha_solicitud = fecha

                    # Generar nuevo folio con formato REQ-DDMMAA-NNN
                    # Extraer el número secuencial del folio actual
                    partes = numero_req_actual.split("-")
                    numero_secuencial = partes[-1]  # Últimos 3 dígitos

                    # Crear nuevo folio: REQ-DDMMAA-NNN
                    nuevo_folio = (
                        f"REQ-{fecha_solicitud.strftime('%d%m%y')}-{numero_secuencial}"
                    )

                    # Verificar que el nuevo folio no exista ya
                    folio_existe = Requisicion.query.filter_by(
                        numero=nuevo_folio
                    ).first()
                    if folio_existe and folio_existe.id != req.id:
                        print(
                            f"[ADVERTENCIA] {numero_req_actual} -> {nuevo_folio} YA EXISTE"
                        )
                        continue

                    # Actualizar
                    folio_anterior = req.numero
                    fecha_anterior = req.fecha_solicitud
                    req.numero = nuevo_folio
                    req.fecha_solicitud = fecha_solicitud

                    print(f"[CORREGIDO] FOLIO")
                    print(f"  Anterior: {folio_anterior}")
                    print(f"  Nuevo:    {nuevo_folio}")
                    print(f"  Fecha:    {fecha_solicitud}")
                    print()

                    actualizadas += 1

                except Exception as e:
                    print(f"[ERROR] {numero_req_actual} - {str(e)}")
                    errores += 1

            # Guardar cambios
            db.session.commit()

            print("=" * 80)
            print("RESULTADO")
            print("=" * 80)
            print(f"Requisiciones corregidas: {actualizadas}")
            print(f"Errores: {errores}")
            print(f"Total: {actualizadas + errores}")

            return actualizadas == (actualizadas + errores)

        except Exception as e:
            print(f"[FATAL] Error al procesar Excel: {str(e)}")
            return False


if __name__ == "__main__":
    try:
        success = corregir_folios()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"[ERROR] {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
