"""
Script para validar e insertar 52 productos corregidos desde Excel
Valida que: Stock Real = OC-INICIAL + OC/Facturas - Requisiciones Entregadas
"""

import openpyxl
import os
from datetime import datetime
from app import db, create_app
from src.models.inventario import Producto
from src.models.compras import OrdenCompraDetalle
from src.models.requisiciones import RequisicionDetalle
from sqlalchemy import func


def leer_excel_productos(archivo_path):
    """Lee el Excel y extrae los productos corregidos"""
    try:
        wb = openpyxl.load_workbook(archivo_path)
        ws = wb.active

        productos_data = []

        # Saltar encabezado (fila 1)
        for row_idx, row in enumerate(
            ws.iter_rows(min_row=2, values_only=True), start=2
        ):
            if row[0] is None:  # Si SKU es None, fin del data
                break

            sku = str(row[0]).strip()
            nombre = str(row[1]).strip() if row[1] else ""
            oc_inicial = float(row[2]) if row[2] else 0
            oc_facturas = float(row[3]) if row[3] else 0
            req_entregadas = float(row[4]) if row[4] else 0
            stock_real = float(row[5]) if row[5] else 0
            estado = str(row[6]).strip() if row[6] else "pendiente"

            productos_data.append(
                {
                    "row": row_idx,
                    "sku": sku,
                    "nombre": nombre,
                    "oc_inicial": oc_inicial,
                    "oc_facturas": oc_facturas,
                    "req_entregadas": req_entregadas,
                    "stock_real": stock_real,
                    "estado": estado,
                }
            )

        return productos_data
    except Exception as e:
        print(f"[ERROR] Al leer Excel: {str(e)}")
        return []


def validar_producto(datos):
    """Valida que las cifras sean correctas"""
    stock_calculado = (
        datos["oc_inicial"] + datos["oc_facturas"] - datos["req_entregadas"]
    )
    stock_real = datos["stock_real"]

    # Permitir diferencia mínima por redondeo
    diferencia = abs(stock_calculado - stock_real)

    return {
        "valido": diferencia < 0.01,
        "stock_calculado": stock_calculado,
        "stock_real": stock_real,
        "diferencia": diferencia,
    }


def obtener_id_producto(sku):
    """Obtiene el ID del producto por SKU"""
    producto = Producto.query.filter_by(sku=sku).first()
    return producto.id if producto else None


def actualizar_stock_producto(producto_id, stock_nuevo):
    """Actualiza el stock del producto"""
    try:
        producto = Producto.query.get(producto_id)
        if producto:
            producto.stock_actual = stock_nuevo
            db.session.commit()
            return True
    except Exception as e:
        db.session.rollback()
        print(f"[ERROR] Al actualizar stock: {str(e)}")
        return False


def main():
    app = create_app()

    # Buscar archivo Excel compartido
    archivos_posibles = [
        "datos_corregidos.xlsx",
        "productos_corregidos.xlsx",
        "PRODUCTOS_CORREGIDOS.xlsx",
        "inventario_corregido.xlsx",
    ]

    archivo_encontrado = None
    for arch in archivos_posibles:
        if os.path.exists(arch):
            archivo_encontrado = arch
            break

    if not archivo_encontrado:
        print("\n[ERROR] No se encontró el archivo Excel de productos corregidos")
        print("       Archivos buscados:")
        for arch in archivos_posibles:
            print(f"         - {arch}")
        print("\nPor favor, especifique el nombre del archivo Excel")
        return

    print(f"\n[*] Leyendo Excel: {archivo_encontrado}")
    productos_data = leer_excel_productos(archivo_encontrado)

    if not productos_data:
        print("[ERROR] No se encontraron productos en el Excel")
        return

    print(f"[OK] Se encontraron {len(productos_data)} productos\n")

    with app.app_context():
        resultados = {
            "total": len(productos_data),
            "validos": 0,
            "errores_validacion": 0,
            "errores_bd": 0,
            "productos_actualizados": 0,
            "detalles": [],
        }

        print("=" * 100)
        print("PROCESANDO PRODUCTOS CORREGIDOS")
        print("=" * 100)

        for datos in productos_data:
            sku = datos["sku"]
            print(f"\n[{datos['row']}] {sku} - {datos['nombre'][:40]}")

            # 1. Validar fórmula
            validacion = validar_producto(datos)

            if not validacion["valido"]:
                print(f"    [ERROR] Validación fallida")
                print(f"            Calculado: {validacion['stock_calculado']}")
                print(f"            Real: {validacion['stock_real']}")
                print(f"            Diferencia: {validacion['diferencia']}")
                resultados["errores_validacion"] += 1
                resultados["detalles"].append(
                    {
                        "sku": sku,
                        "estado": "ERROR_VALIDACION",
                        "diferencia": validacion["diferencia"],
                    }
                )
                continue

            print(f"    [OK] Validación correcta")
            print(f"         OC-INICIAL: {datos['oc_inicial']}")
            print(f"         OC/Facturas: {datos['oc_facturas']}")
            print(f"         Requisiciones: {datos['req_entregadas']}")
            print(f"         Stock Real: {datos['stock_real']}")
            resultados["validos"] += 1

            # 2. Obtener ID del producto
            producto_id = obtener_id_producto(sku)
            if not producto_id:
                print(f"    [ERROR] Producto no encontrado en BD")
                resultados["errores_bd"] += 1
                resultados["detalles"].append(
                    {"sku": sku, "estado": "NO_ENCONTRADO", "diferencia": 0}
                )
                continue

            # 3. Actualizar stock
            if actualizar_stock_producto(producto_id, datos["stock_real"]):
                print(f"    [OK] Stock actualizado a {datos['stock_real']}")
                resultados["productos_actualizados"] += 1
                resultados["detalles"].append(
                    {
                        "sku": sku,
                        "estado": "ACTUALIZADO",
                        "stock_nuevo": datos["stock_real"],
                    }
                )
            else:
                print(f"    [ERROR] No se pudo actualizar stock en BD")
                resultados["errores_bd"] += 1
                resultados["detalles"].append(
                    {"sku": sku, "estado": "ERROR_UPDATE", "diferencia": 0}
                )

        # Generar reporte
        print("\n" + "=" * 100)
        print("REPORTE DE VALIDACIÓN Y ACTUALIZACIÓN")
        print("=" * 100)
        print(f"\nTotal de productos: {resultados['total']}")
        print(f"Validaciones correctas: {resultados['validos']}")
        print(f"Errores de validación: {resultados['errores_validacion']}")
        print(f"Errores en BD: {resultados['errores_bd']}")
        print(f"Productos actualizados: {resultados['productos_actualizados']}")

        if resultados["errores_validacion"] > 0 or resultados["errores_bd"] > 0:
            print("\n[ALERTA] Hay errores a revisar:")
            for detalle in resultados["detalles"]:
                if detalle["estado"] != "ACTUALIZADO":
                    print(f"  - {detalle['sku']}: {detalle['estado']}")

        print("\n" + "=" * 100)
        print(f"Proceso completado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 100 + "\n")


if __name__ == "__main__":
    main()
