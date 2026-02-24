#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GENERADOR DE REPORTE DE INVENTARIO EN EXCEL
Genera un reporte completo con SKU, nombre, inventario inicial, órdenes de compra,
facturas, requisiciones y stock final.
"""

import sqlite3
import pandas as pd
from datetime import datetime


def conectar_db():
    """Conectar a la base de datos"""
    return sqlite3.connect("instance/almacen_pinfra.db")


def obtener_datos_inventario():
    """Obtener todos los datos del inventario"""

    conn = conectar_db()
    cursor = conn.cursor()

    # Consulta principal corregida - cada métrica calculada por separado
    query = """
    SELECT
        p.sku as SKU,
        p.nombre as "Nombre del Producto",

        -- Inventario Inicial (subconsulta)
        COALESCE((
            SELECT SUM(cantidad)
            FROM movimientos_inventario
            WHERE producto_id = p.id AND tipo = 'INVENTARIO_INICIAL'
        ), 0) as "Inventario Inicial",

        -- Órdenes de Compra (subconsulta)
        COALESCE((
            SELECT COUNT(DISTINCT referencia_id)
            FROM movimientos_inventario
            WHERE producto_id = p.id AND referencia_tipo = 'orden_compra'
        ), 0) as "Ordenes de Compra",

        -- Unidades en órdenes de compra (subconsulta)
        COALESCE((
            SELECT SUM(cantidad)
            FROM movimientos_inventario
            WHERE producto_id = p.id AND referencia_tipo = 'orden_compra' AND tipo = 'ENTRADA'
        ), 0) as "unidades en la orden de compra",

        -- Número de Facturas (subconsulta)
        COALESCE((
            SELECT COUNT(DISTINCT referencia_id)
            FROM movimientos_inventario
            WHERE producto_id = p.id AND referencia_tipo = 'factura'
        ), 0) as "Factura",

        -- Unidades en facturas (subconsulta)
        COALESCE((
            SELECT SUM(cantidad)
            FROM movimientos_inventario
            WHERE producto_id = p.id AND referencia_tipo = 'factura' AND tipo = 'ENTRADA'
        ), 0) as "unidades en la factura",

        -- Número de Requisiciones (subconsulta)
        COALESCE((
            SELECT COUNT(DISTINCT referencia_id)
            FROM movimientos_inventario
            WHERE producto_id = p.id AND referencia_tipo = 'requisicion'
        ), 0) as "Número de Requisiciones",

        -- Unidades solicitadas en requisiciones (subconsulta)
        COALESCE((
            SELECT SUM(cantidad_solicitada)
            FROM requisiciones_detalle
            WHERE producto_id = p.id
        ), 0) as "Unidades solicitadas en las requisiciones",

        -- Unidades entregadas en requisiciones (subconsulta)
        COALESCE((
            SELECT SUM(cantidad_entregada)
            FROM requisiciones_detalle
            WHERE producto_id = p.id
        ), 0) as "Unidades entregadas en las requisiciones",

        -- Inventario Final
        p.stock_actual as "Inventario"

    FROM productos p
    WHERE p.activo = 1
    ORDER BY p.sku
    """

    cursor.execute(query)
    resultados = cursor.fetchall()

    # Obtener nombres de columnas
    columnas = [desc[0] for desc in cursor.description]

    conn.close()

    return columnas, resultados


def generar_reporte_excel():
    """Generar el reporte en Excel"""

    print("=== GENERANDO REPORTE DE INVENTARIO EN EXCEL ===")

    # Obtener datos
    columnas, datos = obtener_datos_inventario()

    # Crear DataFrame
    df = pd.DataFrame(datos, columns=columnas)

    # Generar nombre del archivo con timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"reporte_inventario_completo_{timestamp}.xlsx"

    # Crear Excel simple (primero sin formato avanzado)
    with pd.ExcelWriter(nombre_archivo, engine="xlsxwriter") as writer:

        # Hoja principal con datos
        df.to_excel(writer, sheet_name="Inventario Completo", index=False)

        # Obtener el workbook y worksheet para formato
        workbook = writer.book
        worksheet = writer.sheets["Inventario Completo"]

        # Formatos
        header_format = workbook.add_format(
            {
                "bold": True,
                "bg_color": "#4F81BD",
                "font_color": "white",
                "border": 1,
                "align": "center",
                "valign": "vcenter",
            }
        )

        data_format = workbook.add_format(
            {"border": 1, "align": "left", "valign": "vcenter"}
        )

        number_format = workbook.add_format(
            {"border": 1, "align": "right", "valign": "vcenter", "num_format": "#,##0"}
        )

        # Aplicar formatos
        for col_num, column_title in enumerate(df.columns):
            worksheet.write(0, col_num, column_title, header_format)

            # Formato especial para columnas numéricas
            if column_title in [
                "Inventario Inicial",
                "Ordenes de Compra",
                "unidades en la orden de compra",
                "Factura",
                "unidades en la factura",
                "Número de Requisiciones",
                "Unidades solicitadas en las requisiciones",
                "Unidades entregadas en las requisiciones",
                "Inventario",
            ]:
                for row_num in range(1, len(df) + 1):
                    value = df.iloc[row_num - 1, col_num]
                    worksheet.write(row_num, col_num, value, number_format)
            else:
                for row_num in range(1, len(df) + 1):
                    value = df.iloc[row_num - 1, col_num]
                    worksheet.write(row_num, col_num, value, data_format)

        # Ajustar ancho de columnas
        worksheet.set_column("A:A", 15)  # SKU
        worksheet.set_column("B:B", 40)  # Nombre del Producto
        worksheet.set_column("C:I", 12)  # Columnas numéricas
        worksheet.set_column("J:J", 15)  # Unidades entregadas
        worksheet.set_column("K:K", 12)  # Inventario

        # Hoja de resumen
        resumen_data = {
            "Métrica": [
                "Total de Productos",
                "Productos con Inventario Inicial",
                "Total Órdenes de Compra",
                "Total Unidades en Órdenes",
                "Total Facturas",
                "Total Unidades en Facturas",
                "Total Requisiciones",
                "Total Unidades Solicitadas",
                "Total Unidades Entregadas",
                "Valor Total del Inventario",
            ],
            "Valor": [
                len(df),
                len(df[df["Inventario Inicial"] > 0]),
                df["Ordenes de Compra"].sum(),
                df["unidades en la orden de compra"].sum(),
                df["Factura"].sum(),
                df["unidades en la factura"].sum(),
                df["Número de Requisiciones"].sum(),
                df["Unidades solicitadas en las requisiciones"].sum(),
                df["Unidades entregadas en las requisiciones"].sum(),
                df["Inventario"].sum(),
            ],
        }

        df_resumen = pd.DataFrame(resumen_data)
        df_resumen.to_excel(writer, sheet_name="Resumen", index=False)

        # Formato de resumen
        worksheet_resumen = writer.sheets["Resumen"]
        for col_num in range(len(df_resumen.columns)):
            worksheet_resumen.write(
                0, col_num, df_resumen.columns[col_num], header_format
            )

        for row_num in range(len(df_resumen)):
            for col_num in range(len(df_resumen.columns)):
                value = df_resumen.iloc[row_num, col_num]
                if col_num == 1:  # Columna de valores
                    worksheet_resumen.write(row_num + 1, col_num, value, number_format)
                else:
                    worksheet_resumen.write(row_num + 1, col_num, value, data_format)

        worksheet_resumen.set_column("A:A", 30)
        worksheet_resumen.set_column("B:B", 20)

        # Aplicar formatos
        for col_num, column_title in enumerate(df.columns):
            worksheet.write(0, col_num, column_title, header_format)

            # Formato especial para columnas numéricas
            if column_title in [
                "Inventario Inicial",
                "Ordenes de Compra",
                "unidades en la orden de compra",
                "Factura",
                "unidades en la factura",
                "Número de Requisiciones",
                "Unidades solicitadas en las requisiciones",
                "Unidades entregadas en las requisiciones",
                "Inventario",
            ]:
                for row_num in range(1, len(df) + 1):
                    value = df.iloc[row_num - 1, col_num]
                    worksheet.write(row_num, col_num, value, number_format)
            else:
                for row_num in range(1, len(df) + 1):
                    value = df.iloc[row_num - 1, col_num]
                    worksheet.write(row_num, col_num, value, data_format)

        # Ajustar ancho de columnas
        worksheet.set_column("A:A", 15)  # SKU
        worksheet.set_column("B:B", 40)  # Nombre del Producto
        worksheet.set_column("C:I", 12)  # Columnas numéricas
        worksheet.set_column("J:J", 15)  # Unidades entregadas
        worksheet.set_column("K:K", 12)  # Inventario

        # Hoja de resumen
        resumen_data = {
            "Métrica": [
                "Total de Productos",
                "Productos con Inventario Inicial",
                "Total Órdenes de Compra",
                "Total Unidades en Órdenes",
                "Total Facturas",
                "Total Unidades en Facturas",
                "Total Requisiciones",
                "Total Unidades Solicitadas",
                "Total Unidades Entregadas",
                "Valor Total del Inventario",
            ],
            "Valor": [
                len(df),
                len(df[df["Inventario Inicial"] > 0]),
                df["Ordenes de Compra"].sum(),
                df["unidades en la orden de compra"].sum(),
                df["Factura"].sum(),
                df["unidades en la factura"].sum(),
                df["Número de Requisiciones"].sum(),
                df["Unidades solicitadas en las requisiciones"].sum(),
                df["Unidades entregadas en las requisiciones"].sum(),
                df["Inventario"].sum(),
            ],
        }

        df_resumen = pd.DataFrame(resumen_data)
        df_resumen.to_excel(writer, sheet_name="Resumen", index=False)

        # Formato de resumen
        worksheet_resumen = writer.sheets["Resumen"]
        for col_num in range(len(df_resumen.columns)):
            worksheet_resumen.write(
                0, col_num, df_resumen.columns[col_num], header_format
            )

        for row_num in range(len(df_resumen)):
            for col_num in range(len(df_resumen.columns)):
                value = df_resumen.iloc[row_num, col_num]
                if col_num == 1:  # Columna de valores
                    worksheet_resumen.write(row_num + 1, col_num, value, number_format)
                else:
                    worksheet_resumen.write(row_num + 1, col_num, value, data_format)

        worksheet_resumen.set_column("A:A", 30)
        worksheet_resumen.set_column("B:B", 20)

    print(f"✅ Reporte generado exitosamente: {nombre_archivo}")
    print(f"📊 Total de productos incluidos: {len(df)}")

    # Mostrar resumen por consola
    print("\n=== RESUMEN DEL REPORTE ===")
    print(f"Total de productos: {len(df)}")
    print(f"Productos con inventario inicial: {len(df[df['Inventario Inicial'] > 0])}")
    print(f"Total órdenes de compra: {df['Ordenes de Compra'].sum()}")
    print(f"Total unidades en órdenes: {df['unidades en la orden de compra'].sum()}")
    print(f"Total facturas: {df['Factura'].sum()}")
    print(f"Total unidades en facturas: {df['unidades en la factura'].sum()}")
    print(f"Total requisiciones: {df['Número de Requisiciones'].sum()}")
    print(
        f"Total unidades solicitadas: {df['Unidades solicitadas en las requisiciones'].sum()}"
    )
    print(
        f"Total unidades entregadas: {df['Unidades entregadas en las requisiciones'].sum()}"
    )
    print(f"Valor total del inventario: {df['Inventario'].sum()}")

    return nombre_archivo


def main():
    """Función principal"""
    try:
        archivo_generado = generar_reporte_excel()
        print(f"\n🎯 Reporte completado exitosamente: {archivo_generado}")
        print("📂 El archivo se encuentra en el directorio actual del proyecto")

    except Exception as e:
        print(f"❌ Error al generar el reporte: {str(e)}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
