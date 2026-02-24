"""
Corrección de discrepancias - Actualizar stock_actual a Stock REAL del Excel
"""

import openpyxl
import json
import logging
from app import app, db
from src.models.inventario import Producto, MovimientoInventario
from datetime import datetime

# Suprimir logs
logging.getLogger("sqlalchemy.engine").setLevel(logging.CRITICAL)

ARCHIVO_EXCEL = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\Inventario_COMPLETO.xlsx"

print("=" * 120)
print("CORRECCION DE DISCREPANCIAS - AJUSTAR STOCK A VALORES REALES DEL EXCEL")
print("=" * 120)
print()

try:
    # Cargar Excel
    wb = openpyxl.load_workbook(ARCHIVO_EXCEL)
    ws = wb["Inventario"]

    # Leer Stock REAL
    datos_excel = {}
    for row_idx in range(3, ws.max_row + 1):
        sku = ws.cell(row_idx, 1).value
        if not sku:
            continue

        datos_excel[sku] = {
            "stock_real": ws.cell(row_idx, 9).value,
        }

    print("[OK] Datos cargados del Excel: %d productos" % len(datos_excel))
    print()

    # Conectar a BD y hacer correcciones
    with app.app_context():
        productos = Producto.query.all()
        print("[OK] Productos en base de datos: %d" % len(productos))
        print()

        # Recopilar cambios
        cambios = []

        print("=" * 120)
        print("PROCESANDO CORRECCIONES")
        print("=" * 120)
        print()

        for prod in productos:
            if prod.sku not in datos_excel:
                continue

            stock_real_excel = datos_excel[prod.sku]["stock_real"]
            stock_actual_db = prod.stock_actual

            try:
                stock_real_excel = float(stock_real_excel) if stock_real_excel else 0
                stock_actual_db = float(stock_actual_db) if stock_actual_db else 0
            except:
                continue

            diferencia = stock_real_excel - stock_actual_db

            if abs(diferencia) > 0.01:
                # Registrar el cambio
                cambios.append(
                    {
                        "sku": prod.sku,
                        "producto": prod.nombre,
                        "stock_anterior": stock_actual_db,
                        "stock_nuevo": stock_real_excel,
                        "diferencia": diferencia,
                    }
                )

                # Actualizar el producto
                prod.stock_actual = stock_real_excel

                # Crear un movimiento de inventario para auditoría
                movimiento = MovimientoInventario(
                    producto_id=prod.id,
                    tipo_movimiento="AJUSTE",
                    cantidad=diferencia,
                    motivo="Ajuste por reconciliacion con Stock REAL del archivo Excel del %s"
                    % datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                    usuario_id=1,  # Usuario admin
                    referencia="CORRECCION_EXCEL_%s"
                    % datetime.now().strftime("%Y%m%d"),
                )
                db.session.add(movimiento)

        print("Cambios a realizar:")
        print("-" * 140)
        print(
            "%-15s %-45s %-15s %-15s %-15s"
            % ("SKU", "Producto", "Stock Anterior", "Stock Nuevo", "Diferencia")
        )
        print("-" * 140)

        for cambio in sorted(cambios, key=lambda x: abs(x["diferencia"]), reverse=True):
            print(
                "%-15s %-45s %15.2f %15.2f %+15.2f"
                % (
                    cambio["sku"],
                    cambio["producto"][:45],
                    cambio["stock_anterior"],
                    cambio["stock_nuevo"],
                    cambio["diferencia"],
                )
            )

        print()
        print("Total de productos a corregir: %d" % len(cambios))
        print()

        # Confirmar y aplicar cambios
        respuesta = input("CONFIRMA APLICAR ESTOS CAMBIOS? (S/N): ").upper()

        if respuesta == "S":
            try:
                db.session.commit()
                print()
                print("[OK] Cambios aplicados exitosamente!")
                print()

                # Guardar reporte
                with open("correccion_aplicada.json", "w", encoding="utf-8") as f:
                    json.dump(cambios, f, indent=2, ensure_ascii=False, default=str)

                print("[OK] Reporte guardado en 'correccion_aplicada.json'")
                print()

                # Mostrar resumen
                print("=" * 120)
                print("RESUMEN DE CORRECCION")
                print("=" * 120)
                print()
                print("Total de productos corregidos: %d" % len(cambios))
                print(
                    "Total de unidades ajustadas: %.2f"
                    % sum(abs(c["diferencia"]) for c in cambios)
                )

                positivos = sum(c["diferencia"] for c in cambios if c["diferencia"] > 0)
                negativos = sum(c["diferencia"] for c in cambios if c["diferencia"] < 0)
                print("Ajustes positivos (agregar stock): %.2f unidades" % positivos)
                print(
                    "Ajustes negativos (restar stock): %.2f unidades" % abs(negativos)
                )
                print()

            except Exception as e:
                db.session.rollback()
                print("[ERROR] No se pudieron aplicar los cambios: %s" % str(e))
        else:
            print()
            print("[CANCELADO] No se aplicaron cambios")

except Exception as e:
    print("[ERROR] %s" % str(e))
    import traceback

    traceback.print_exc()
