#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cargar datos del Excel de inventario al sistema
Usa el conteo físico del Excel como la fuente de verdad
"""

import pandas as pd
import sys
from pathlib import Path

# Agregar el directorio del proyecto al path
sys.path.insert(0, str(Path(__file__).parent))

from app import create_app, db
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle


def cargar_inventario_desde_excel():
    """Carga los datos del inventario desde el archivo Excel"""

    # Ruta del archivo Excel
    excel_path = (
        Path(__file__).parent / "Archivos Compartidos" / "Inventario_COMPLETO.xlsx"
    )

    print(f"\n[INFO] Buscando archivo en: {excel_path}")
    print(f"[INFO] Archivo existe: {excel_path.exists()}")

    if not excel_path.exists():
        print(f"[ERROR] Archivo no encontrado: {excel_path}")
        return False

    try:
        # Leer el archivo Excel
        print("\n[OK] Leyendo archivo Excel...")
        df = pd.read_excel(excel_path)

        print(f"[OK] Filas en Excel: {len(df)}")
        print(f"[OK] Columnas encontradas: {list(df.columns)}")

        # Mostrar primeras filas
        print("\n[PREVIEW] Primeras filas del Excel:")
        print(df.head())

        # Crear la app
        app = create_app()

        with app.app_context():
            # Buscar la orden de compra 'OC-INICIAL'
            oc_inicial = OrdenCompra.query.filter_by(numero="OC-INICIAL").first()

            if not oc_inicial:
                print("[ERROR] No encontrada OC-INICIAL")
                return False

            print(f"\n[OK] Encontrada OC-INICIAL con ID: {oc_inicial.id}")

            # Limpiar datos anteriores
            print("\n[OK] Limpiando datos anteriores...")
            OrdenCompraDetalle.query.filter_by(orden_compra_id=oc_inicial.id).delete()
            db.session.commit()
            print("[OK] Datos anteriores eliminados")

            # Procesar cada fila
            print("\n[OK] Cargando datos desde Excel...")
            productos_actualizados = 0
            productos_no_encontrados = []

            for idx, row in df.iterrows():
                try:
                    # Obtener columnas relevantes
                    sku = (
                        str(row.get("SKU", "")).strip()
                        if pd.notna(row.get("SKU"))
                        else None
                    )
                    entregado = row.get("ENTREGADO", 0)
                    stock_real = row.get("Stock_REAL", 0)

                    # Convertir a números si es necesario
                    try:
                        entregado = float(entregado) if pd.notna(entregado) else 0
                        stock_real = float(stock_real) if pd.notna(stock_real) else 0
                    except:
                        entregado = 0
                        stock_real = 0

                    if not sku:
                        continue

                    # Buscar el producto
                    producto = Producto.query.filter_by(sku=sku).first()
                    if not producto:
                        productos_no_encontrados.append(sku)
                        continue

                    # Crear registro en OC-INICIAL con el valor de ENTREGADO
                    if entregado > 0:
                        detalle = OrdenCompraDetalle(
                            orden_compra_id=oc_inicial.id,
                            producto_id=producto.id,
                            cantidad=entregado,
                            cantidad_recibida=entregado,
                        )
                        db.session.add(detalle)

                    # Actualizar stock_actual con Stock_REAL
                    producto.stock_actual = stock_real
                    db.session.add(producto)

                    productos_actualizados += 1

                    if productos_actualizados % 10 == 0:
                        print(f"  [{productos_actualizados}] Productos procesados...")

                except Exception as e:
                    print(f"[WARN] Error procesando fila {idx}: {e}")
                    continue

            # Guardar cambios
            print("\n[OK] Guardando cambios en la base de datos...")
            db.session.commit()

            # Verificación final
            print("\n[VERIFY] Verificación final:")
            oc_inicial_detalle = OrdenCompraDetalle.query.filter_by(
                orden_compra_id=oc_inicial.id
            ).count()
            print(f"[OK] Registros en OC-INICIAL: {oc_inicial_detalle}")

            # Calcular totales
            total_entregado = (
                db.session.query(db.func.sum(OrdenCompraDetalle.cantidad))
                .filter_by(orden_compra_id=oc_inicial.id)
                .scalar()
                or 0
            )

            total_stock = (
                db.session.query(db.func.sum(Producto.stock_actual)).scalar() or 0
            )

            print(f"[OK] Total OC-INICIAL: {total_entregado:.0f} unidades")
            print(f"[OK] Total Stock: {total_stock:.0f} unidades")
            print(f"[OK] Productos actualizados: {productos_actualizados}")

            if productos_no_encontrados:
                print(
                    f"[WARN] Productos no encontrados: {len(productos_no_encontrados)}"
                )
                for sku in productos_no_encontrados[:5]:
                    print(f"       - {sku}")

            print("\n[SUCCESS] ¡Carga completada exitosamente!")
            return True

    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback

        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = cargar_inventario_desde_excel()
    sys.exit(0 if success else 1)
