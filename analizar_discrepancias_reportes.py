import pandas as pd
import sqlite3
from datetime import datetime


def analizar_reporte_auditoria():
    """Analizar el contenido del reporte de auditoría"""

    print("=== ANÁLISIS DEL REPORTE DE AUDITORÍA ===")

    try:
        # Leer el archivo de auditoría
        df_auditoria = pd.read_excel("REPORTE_AUDITORIA_ALMACEN_PINFRA.xlsx")
        print(f"Columnas en reporte de auditoría: {list(df_auditoria.columns)}")
        print(f"Total de filas: {len(df_auditoria)}")

        # Mostrar primeras filas
        print("\nPrimeras 5 filas del reporte de auditoría:")
        print(df_auditoria.head())

        # Estadísticas básicas
        print("\nEstadísticas del reporte de auditoría:")
        for col in df_auditoria.select_dtypes(include=["number"]).columns:
            print(
                f"  {col}: suma={df_auditoria[col].sum():.2f}, promedio={df_auditoria[col].mean():.2f}"
            )

        return df_auditoria

    except Exception as e:
        print(f"Error al leer reporte de auditoría: {e}")
        return None


def analizar_reporte_generado():
    """Analizar el contenido del reporte generado"""

    print("\n=== ANÁLISIS DEL REPORTE GENERADO ===")

    try:
        # Leer el archivo generado (último)
        import glob

        archivos = glob.glob("reporte_inventario_completo_*.xlsx")
        if archivos:
            archivo_mas_reciente = max(archivos, key=lambda x: x)
            print(f"Leyendo archivo: {archivo_mas_reciente}")

            df_generado = pd.read_excel(archivo_mas_reciente)
            print(f"Columnas en reporte generado: {list(df_generado.columns)}")
            print(f"Total de filas: {len(df_generado)}")

            # Mostrar primeras filas
            print("\nPrimeras 5 filas del reporte generado:")
            print(df_generado.head())

            # Estadísticas básicas
            print("\nEstadísticas del reporte generado:")
            for col in df_generado.select_dtypes(include=["number"]).columns:
                print(
                    f"  {col}: suma={df_generado[col].sum():.2f}, promedio={df_generado[col].mean():.2f}"
                )

            return df_generado
        else:
            print("No se encontraron archivos de reporte generado")
            return None

    except Exception as e:
        print(f"Error al leer reporte generado: {e}")
        return None


def comparar_reportes(df_auditoria, df_generado):
    """Comparar los dos reportes"""

    print("\n=== COMPARACIÓN DE REPORTES ===")

    if df_auditoria is None or df_generado is None:
        print("No se pueden comparar los reportes")
        return

    # Comparar columnas
    cols_auditoria = set(df_auditoria.columns)
    cols_generado = set(df_generado.columns)

    print(f"Columnas en auditoría: {len(cols_auditoria)}")
    print(f"Columnas en generado: {len(cols_generado)}")
    print(f"Columnas comunes: {len(cols_auditoria & cols_generado)}")
    print(f"Columnas solo en auditoría: {cols_auditoria - cols_generado}")
    print(f"Columnas solo en generado: {cols_generado - cols_auditoria}")

    # Comparar totales para columnas numéricas comunes
    cols_comunes = cols_auditoria & cols_generado
    cols_numericas_comunes = []

    for col in cols_comunes:
        if pd.api.types.is_numeric_dtype(
            df_auditoria[col]
        ) and pd.api.types.is_numeric_dtype(df_generado[col]):
            cols_numericas_comunes.append(col)

    print(f"\nComparación de columnas numéricas comunes:")
    for col in cols_numericas_comunes:
        suma_auditoria = df_auditoria[col].sum()
        suma_generada = df_generado[col].sum()
        diferencia = abs(suma_auditoria - suma_generada)

        status = "✅ IGUAL" if diferencia < 0.01 else "❌ DIFERENTE"

        print(f"  {col}:")
        print(f"    Auditoría: {suma_auditoria:.2f}")
        print(f"    Generado:  {suma_generada:.2f}")
        print(f"    Diferencia: {diferencia:.2f} {status}")


def analizar_consulta_sql():
    """Analizar la consulta SQL utilizada en el reporte generado"""

    print("\n=== ANÁLISIS DE LA CONSULTA SQL ===")

    consulta = """
    SELECT
        p.sku as SKU,
        p.nombre as "Nombre del Producto",

        -- Inventario Inicial
        COALESCE(SUM(CASE WHEN mi.tipo = 'INVENTARIO_INICIAL' THEN mi.cantidad ELSE 0 END), 0) as "Inventario Inicial",

        -- Órdenes de Compra
        COUNT(DISTINCT CASE WHEN mi.referencia_tipo = 'orden_compra' THEN mi.referencia_id END) as "Ordenes de Compra",
        COALESCE(SUM(CASE WHEN mi.referencia_tipo = 'orden_compra' AND mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) as "unidades en la orden de compra",

        -- Facturas
        COUNT(DISTINCT CASE WHEN mi.referencia_tipo = 'factura' THEN mi.referencia_id END) as "Factura",
        COALESCE(SUM(CASE WHEN mi.referencia_tipo = 'factura' AND mi.tipo = 'ENTRADA' THEN mi.cantidad ELSE 0 END), 0) as "unidades en la factura",

        -- Requisiciones
        COUNT(DISTINCT CASE WHEN mi.referencia_tipo = 'requisicion' THEN mi.referencia_id END) as "Número de Requisiciones",
        COALESCE(SUM(CASE WHEN mi.referencia_tipo = 'requisicion' AND mi.tipo = 'SALIDA' THEN mi.cantidad ELSE 0 END), 0) as "Unidades solicitadas en las requisiciones",

        -- Unidades entregadas (de la tabla requisiciones_detalle)
        COALESCE(SUM(rd.cantidad_entregada), 0) as "Unidades entregadas en las requisiciones",

        -- Inventario Final
        p.stock_actual as "Inventario"

    FROM productos p
    LEFT JOIN movimientos_inventario mi ON p.id = mi.producto_id
    LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
    WHERE p.activo = 1
    GROUP BY p.id, p.sku, p.nombre, p.stock_actual
    ORDER BY p.sku
    """

    print("Consulta SQL utilizada:")
    print(consulta)

    # Ejecutar la consulta y mostrar algunos resultados
    conn = sqlite3.connect("instance/almacen_pinfra.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM productos WHERE activo = 1")
    total_productos = cursor.fetchone()[0]
    print(f"\nTotal de productos activos en BD: {total_productos}")

    # Verificar algunos cálculos manualmente
    cursor.execute(
        """
    SELECT
        COUNT(DISTINCT CASE WHEN referencia_tipo = 'factura' THEN referencia_id END) as facturas,
        SUM(CASE WHEN referencia_tipo = 'factura' AND tipo = 'ENTRADA' THEN cantidad ELSE 0 END) as unidades_facturas
    FROM movimientos_inventario
    """
    )
    facturas_data = cursor.fetchone()
    print(f"Facturas distintas: {facturas_data[0]}")
    print(f"Unidades en facturas: {facturas_data[1]}")

    conn.close()


def main():
    """Función principal"""
    print("=== ANÁLISIS COMPARATIVO DE REPORTES ===\n")

    # Analizar ambos reportes
    df_auditoria = analizar_reporte_auditoria()
    df_generado = analizar_reporte_generado()

    # Comparar
    comparar_reportes(df_auditoria, df_generado)

    # Analizar consulta
    analizar_consulta_sql()

    print("\n=== CONCLUSIONES ===")
    print(
        "Revisar las diferencias encontradas y ajustar la consulta SQL según sea necesario."
    )


if __name__ == "__main__":
    main()
