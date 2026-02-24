#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para corregir folios de requisiciones directamente usando el contexto de Flask
"""

import sys
import openpyxl
from datetime import datetime

# Importar la aplicación Flask y los modelos
from app import create_app, db
from src.models.requisicion import Requisicion

# Crear contexto de aplicación
app = create_app()

with app.app_context():
    # Cargar datos del Excel
    excel_file = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REQ-PENDIENTES.xlsx"

    try:
        wb = openpyxl.load_workbook(excel_file)
        ws = wb.active

        print("=" * 80)
        print("CORRIGIENDO FOLIOS DE REQUISICIONES DIRECTAMENTE EN LA BD")
        print("=" * 80)

        actualizadas = 0
        errores = 0

        # Saltar encabezado
        for row in ws.iter_rows(min_row=2, values_only=False):
            numero_req = row[0].value  # Columna A: REQUISICIÓN
            fecha = row[1].value  # Columna B: FECHA

            if not numero_req or not fecha:
                continue

            # Convertir fecha si es necesario
            if isinstance(fecha, datetime):
                fecha_solicitud = fecha.date()
            else:
                try:
                    fecha_solicitud = datetime.strptime(str(fecha), "%Y-%m-%d").date()
                except:
                    print(f"[ERROR] {numero_req}: No se pudo parsear la fecha: {fecha}")
                    errores += 1
                    continue

            # Buscar la requisición por folio actual
            req = Requisicion.query.filter_by(numero=numero_req).first()

            if not req:
                print(f"[NO ENCONTRADA] {numero_req}")
                continue

            # Generar nuevo folio: REQ-DDMMAA-NNN
            partes = numero_req.split("-")
            if len(partes) >= 3:
                numero_secuencial = partes[-1]  # Últimos 3 dígitos
                nuevo_folio = (
                    f"REQ-{fecha_solicitud.strftime('%d%m%y')}-{numero_secuencial}"
                )

                # Actualizar
                req.numero = nuevo_folio
                req.fecha_solicitud = fecha_solicitud

                db.session.commit()
                print(f"[ACTUALIZADO] {numero_req} → {nuevo_folio} | {fecha_solicitud}")
                actualizadas += 1
            else:
                print(f"[ERROR] {numero_req}: Formato de folio inválido")
                errores += 1

        print("\n" + "=" * 80)
        print(f"RESULTADO: {actualizadas} actualizadas, {errores} errores")
        print("=" * 80)

    except FileNotFoundError:
        print(f"ERROR: No se encontró el archivo Excel: {excel_file}")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
