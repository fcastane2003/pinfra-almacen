import sqlite3
import pandas as pd
from datetime import datetime


def generar_reporte_auditoria():
    """Genera el reporte de auditoría de almacén PINFRA"""

    conn = sqlite3.connect("instance/almacen_pinfra.db")
    cursor = conn.cursor()

    print("=== GENERANDO REPORTE DE AUDITORÍA ===")

    # Consulta principal para obtener datos de auditoría por producto
    query = """
    SELECT
        p.sku as SKU,
        p.nombre as Nombre,
        COALESCE(inv_totales.inv_inicial, 0) as Inv_Inicial,
        COALESCE(oc_totales.oc_count, 0) as OC,
        COALESCE(oc_totales.oc_cantidad, 0) as Uds_OC,
        COALESCE(fact_totales.fact_count, 0) as Facturas,
        COALESCE(fact_totales.fact_cantidad, 0) as Uds_Factura,
        COALESCE(req_totales.req_count, 0) as Num_Req,
        COALESCE(req_totales.req_solicitadas, 0) as Uds_Solicitadas,
        COALESCE(req_totales.req_entregadas, 0) as Uds_Entregadas,
        -- Calcular stock actual correctamente: Inv_Inicial + Facturas_Entradas - Requisiciones_Entregadas
        (COALESCE(inv_totales.inv_inicial, 0) +
         COALESCE(fact_totales.fact_cantidad, 0) -
         COALESCE(req_totales.req_entregadas, 0)) as Inv_Actual
    FROM productos p

    -- Subconsulta para totales de inventario inicial
    LEFT JOIN (
        SELECT producto_id,
               SUM(CASE WHEN tipo = 'INVENTARIO_INICIAL' THEN cantidad ELSE 0 END) as inv_inicial
        FROM movimientos_inventario
        GROUP BY producto_id
    ) inv_totales ON p.id = inv_totales.producto_id

    -- Subconsulta para totales de órdenes de compra
    LEFT JOIN (
        SELECT producto_id,
               COUNT(DISTINCT referencia_id) as oc_count,
               SUM(cantidad) as oc_cantidad
        FROM movimientos_inventario
        WHERE referencia_tipo = 'orden_compra'
        GROUP BY producto_id
    ) oc_totales ON p.id = oc_totales.producto_id

    -- Subconsulta para totales de facturas
    LEFT JOIN (
        SELECT producto_id,
               COUNT(DISTINCT referencia_id) as fact_count,
               SUM(CASE WHEN tipo = 'ENTRADA' THEN cantidad ELSE 0 END) as fact_cantidad
        FROM movimientos_inventario
        WHERE referencia_tipo = 'factura'
        GROUP BY producto_id
    ) fact_totales ON p.id = fact_totales.producto_id

    -- Subconsulta para totales de requisiciones
    LEFT JOIN (
        SELECT rd.producto_id,
               COUNT(DISTINCT rd.requisicion_id) as req_count,
               SUM(rd.cantidad_solicitada) as req_solicitadas,
               SUM(rd.cantidad_entregada) as req_entregadas
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON rd.requisicion_id = r.id AND r.estado IN ('Aprobada', 'Entregada', 'Completada')
        GROUP BY rd.producto_id
    ) req_totales ON p.id = req_totales.producto_id

    ORDER BY p.sku
    """

    df_auditoria = pd.read_sql_query(query, conn)

    # Calcular totales
    totales = {
        "SKU": "TOTALES",
        "Nombre": "",
        "Inv_Inicial": df_auditoria["Inv_Inicial"].sum(),
        "OC": df_auditoria["OC"].sum(),
        "Uds_OC": df_auditoria["Uds_OC"].sum(),
        "Facturas": df_auditoria["Facturas"].sum(),
        "Uds_Factura": df_auditoria["Uds_Factura"].sum(),
        "Num_Req": df_auditoria["Num_Req"].sum(),
        "Uds_Solicitadas": df_auditoria["Uds_Solicitadas"].sum(),
        "Uds_Entregadas": df_auditoria["Uds_Entregadas"].sum(),
        "Inv_Actual": df_auditoria["Inv_Actual"].sum(),
    }

    # Agregar fila de totales
    df_totales = pd.DataFrame([totales])
    df_auditoria = pd.concat([df_auditoria, df_totales], ignore_index=True)

    # Crear archivo Excel con el formato correcto
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_archivo = f"REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx"

    with pd.ExcelWriter(nombre_archivo, engine="xlsxwriter") as writer:
        # Crear hoja con 3 filas vacías al inicio (como en el original)
        workbook = writer.book
        worksheet = workbook.add_worksheet("Auditoria")

        # Títulos
        title_format = workbook.add_format(
            {"bold": True, "font_size": 14, "align": "center", "valign": "vcenter"}
        )

        header_format = workbook.add_format(
            {"bold": True, "bg_color": "#D9E1F2", "border": 1, "align": "center"}
        )

        data_format = workbook.add_format({"border": 1, "align": "center"})

        number_format = workbook.add_format(
            {"border": 1, "align": "center", "num_format": "#,##0"}
        )

        # Título principal
        worksheet.merge_range(
            "A1:K1", "REPORTE DE AUDITORÍA - ALMACÉN PINFRA", title_format
        )
        worksheet.merge_range(
            "A2:K2",
            f'Generado: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}',
            title_format,
        )

        # Encabezados (fila 4)
        headers = [
            "SKU",
            "Nombre",
            "Inv_Inicial",
            "OC",
            "Uds_OC",
            "Facturas",
            "Uds_Factura",
            "Num_Req",
            "Uds_Solicitadas",
            "Uds_Entregadas",
            "Inv_Actual",
        ]
        for col, header in enumerate(headers):
            worksheet.write(3, col, header, header_format)

        # Datos (desde fila 5)
        for row_idx, (_, row) in enumerate(df_auditoria.iterrows(), 4):
            for col_idx, (col_name, value) in enumerate(row.items()):
                if col_name in [
                    "Inv_Inicial",
                    "Uds_OC",
                    "Uds_Factura",
                    "Uds_Solicitadas",
                    "Uds_Entregadas",
                    "Inv_Actual",
                ]:
                    # Formato numérico para cantidades
                    worksheet.write_number(
                        row_idx,
                        col_idx,
                        float(value) if pd.notna(value) else 0,
                        number_format,
                    )
                elif col_name in ["OC", "Facturas", "Num_Req"]:
                    # Formato numérico para conteos
                    worksheet.write_number(
                        row_idx,
                        col_idx,
                        int(value) if pd.notna(value) else 0,
                        data_format,
                    )
                else:
                    # Formato texto para SKU y Nombre
                    worksheet.write(
                        row_idx,
                        col_idx,
                        str(value) if pd.notna(value) else "",
                        data_format,
                    )

        # Ajustar ancho de columnas
        worksheet.set_column("A:A", 12)  # SKU
        worksheet.set_column("B:B", 40)  # Nombre
        worksheet.set_column("C:K", 12)  # Números

    conn.close()

    print(f"✅ Reporte de auditoría generado: {nombre_archivo}")
    print(
        f"📊 Total de productos incluidos: {len(df_auditoria) - 1}"
    )  # -1 por la fila de totales
    print(f"📦 Total unidades en inventario: {totales['Inv_Actual']}")

    return nombre_archivo


if __name__ == "__main__":
    generar_reporte_auditoria()
