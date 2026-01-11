#!/usr/bin/env python3
"""
Extrae todos los datos del respaldo COMPLETO y los carga a la BD actual
Incluyendo creación de OC-INICIAL para FIFO
"""

import sqlite3
from datetime import datetime
from pathlib import Path
import json

RESPALDO = r"backups\almacen_pinfra_COMPLETO_20260108_085029.db"
BD_ACTUAL = r"instance\almacen_pinfra.db"


def obtener_conexion(path):
    """Obtiene conexión a BD"""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def copiar_tabla(cursor_src, cursor_dst, tabla):
    """Copia una tabla completa del respaldo a la BD actual"""
    try:
        cursor_src.execute(f"SELECT * FROM {tabla}")
        filas = cursor_src.fetchall()

        if not filas:
            return 0

        # Obtener nombres de columnas
        cursor_src.execute(f"PRAGMA table_info({tabla})")
        columnas = [col[1] for col in cursor_src.fetchall()]

        # Preparar INSERT
        placeholders = ", ".join(["?" for _ in columnas])
        columnas_str = ", ".join(columnas)
        insert_sql = f"INSERT INTO {tabla} ({columnas_str}) VALUES ({placeholders})"

        # Insertar filas
        for fila in filas:
            valores = [fila[col] for col in columnas]
            cursor_dst.execute(insert_sql, valores)

        return len(filas)
    except Exception as e:
        print(f"⚠️  Error copiando {tabla}: {e}")
        return 0


def crear_oc_inicial(cursor_bd):
    """
    Crea la OC-INICIAL que establece el inventario base
    Necesaria para que el FIFO funcione correctamente
    """
    try:
        print("\n🎯 Creando OC-INICIAL...")

        # Primero obtener todos los productos con sus costos
        cursor_bd.execute(
            """
            SELECT id, sku, nombre, costo_unitario FROM productos 
            ORDER BY id
        """
        )
        productos = cursor_bd.fetchall()

        # Crear la orden de compra INICIAL
        numero_oc = "OC-INICIAL"
        estado = "Completada"
        fecha = datetime(2025, 1, 1).isoformat()

        # Obtener o crear proveedor INICIAL
        cursor_bd.execute("SELECT id FROM proveedores WHERE nombre LIKE '%INICIAL%'")
        proveedor = cursor_bd.fetchone()

        if not proveedor:
            # Crear proveedor INICIAL
            cursor_bd.execute(
                """
                INSERT INTO proveedores (nombre, contacto, email, telefono, activo)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    "PROVEEDOR INICIAL - INVENTARIO BASE",
                    "Sistema",
                    "sistema@pinfra.com.mx",
                    "000-0000",
                    1,
                ),
            )
            proveedor_id = cursor_bd.lastrowid
        else:
            proveedor_id = proveedor[0]

        # Total de la OC (suma del costo de todos los productos con stock)
        total_oc = 0
        detalles = []

        for prod in productos:
            prod_id = prod[0]
            sku = prod[1]
            nombre = prod[2]
            costo = float(prod[3])

            # Obtener stock actual (será la cantidad inicial)
            cursor_bd.execute(
                "SELECT stock_actual FROM productos WHERE id = ?", (prod_id,)
            )
            stock_row = cursor_bd.fetchone()
            cantidad = int(stock_row[0]) if stock_row else 0

            if cantidad > 0:
                subtotal = cantidad * costo
                total_oc += subtotal
                detalles.append(
                    {
                        "producto_id": prod_id,
                        "cantidad": cantidad,
                        "costo_unitario": costo,
                        "subtotal": subtotal,
                    }
                )

        # Insertar OC-INICIAL
        cursor_bd.execute(
            """
            INSERT INTO ordenes_compra 
            (numero, proveedor_id, estado, fecha_creacion, total, usuario_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (numero_oc, proveedor_id, estado, fecha, total_oc, 1),
        )  # usuario_id=1 es admin

        oc_id = cursor_bd.lastrowid

        # Insertar detalles de la OC
        for detalle in detalles:
            cursor_bd.execute(
                """
                INSERT INTO ordenes_compra_detalle 
                (orden_compra_id, producto_id, cantidad, costo_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    oc_id,
                    detalle["producto_id"],
                    detalle["cantidad"],
                    detalle["costo_unitario"],
                    detalle["subtotal"],
                ),
            )

        # Crear factura inicial correspondiente
        cursor_bd.execute(
            """
            INSERT INTO facturas 
            (numero, orden_compra_id, estado, fecha_creacion, total)
            VALUES (?, ?, ?, ?, ?)
        """,
            ("FAC-INICIAL", oc_id, "Pagada", fecha, total_oc),
        )

        factura_id = cursor_bd.lastrowid

        # Crear detalles de factura
        for detalle in detalles:
            cursor_bd.execute(
                """
                INSERT INTO facturas_detalle 
                (factura_id, producto_id, cantidad, costo_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    factura_id,
                    detalle["producto_id"],
                    detalle["cantidad"],
                    detalle["costo_unitario"],
                    detalle["subtotal"],
                ),
            )

        # Crear lotes para FIFO (uno por producto)
        print(f"   - Creando lotes FIFO...")
        for detalle in detalles:
            numero_lote = f"INICIAL-{detalle['producto_id']}"
            cursor_bd.execute(
                """
                INSERT INTO lotes 
                (numero_lote, producto_id, cantidad_inicial, cantidad_actual, 
                 fecha_ingreso, estado, orden_compra_id)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    numero_lote,
                    detalle["producto_id"],
                    detalle["cantidad"],
                    detalle["cantidad"],
                    fecha,
                    "Disponible",
                    oc_id,
                ),
            )

        print(f"   ✅ OC-INICIAL creada exitosamente")
        print(f"      - Número: {numero_oc}")
        print(f"      - Productos: {len(detalles)}")
        print(f"      - Total: ${total_oc:,.2f}")
        print(f"      - Lotes FIFO: {len(detalles)}")

        return True

    except Exception as e:
        print(f"   ❌ Error creando OC-INICIAL: {e}")
        import traceback

        traceback.print_exc()
        return False


def main():
    print("\n" + "=" * 70)
    print("  📦 CARGAR DATOS DEL RESPALDO AL SISTEMA")
    print("=" * 70)

    try:
        # Conexiones
        print("\n🔗 Conectando a bases de datos...")
        conn_src = obtener_conexion(RESPALDO)
        conn_dst = obtener_conexion(BD_ACTUAL)
        cursor_src = conn_src.cursor()
        cursor_dst = conn_dst.cursor()

        # Tablas a copiar (sin usuarios que ya están)
        tablas_copiar = [
            "categorias_productos",
            "marcas",
            "unidades_medida",
            "areas",
            "turnos",
            "ubicaciones",
            "proveedores",
            "productos",
            "ordenes_compra",
            "ordenes_compra_detalle",
            "facturas",
            "facturas_detalle",
            "requisiciones",
            "requisiciones_detalle",
            "requisiciones_estados",
            "movimientos_inventario",
            "alertas",
        ]

        print("\n📊 Copiando tablas...")
        total_filas = 0

        for tabla in tablas_copiar:
            # Verificar si la tabla existe en el destino
            cursor_dst.execute(
                """
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name=?
            """,
                (tabla,),
            )

            if cursor_dst.fetchone():
                filas = copiar_tabla(cursor_src, cursor_dst, tabla)
                if filas > 0:
                    print(f"   ✅ {tabla:30} -> {filas:5} filas")
                    total_filas += filas
                else:
                    print(f"   ⏭️  {tabla:30} -> vacía")

        # Confirmar cambios antes de crear OC-INICIAL
        conn_dst.commit()
        print(f"\n   📦 Total de filas copiadas: {total_filas}")

        # Crear OC-INICIAL (CRÍTICA para FIFO)
        crear_oc_inicial(cursor_dst)

        # Confirmar todos los cambios
        conn_dst.commit()

        print("\n" + "=" * 70)
        print("  ✅ DATOS CARGADOS EXITOSAMENTE")
        print("=" * 70)

        # Resumen final
        print("\n📋 RESUMEN:")
        cursor_dst.execute("SELECT COUNT(*) FROM productos")
        print(f"   Productos: {cursor_dst.fetchone()[0]}")

        cursor_dst.execute("SELECT COUNT(*) FROM proveedores")
        print(f"   Proveedores: {cursor_dst.fetchone()[0]}")

        cursor_dst.execute("SELECT COUNT(*) FROM ordenes_compra")
        print(f"   Órdenes de Compra: {cursor_dst.fetchone()[0]} (inc. OC-INICIAL)")

        cursor_dst.execute("SELECT COUNT(*) FROM requisiciones")
        print(f"   Requisiciones: {cursor_dst.fetchone()[0]}")

        cursor_dst.execute("SELECT COUNT(*) FROM lotes")
        print(f"   Lotes (FIFO): {cursor_dst.fetchone()[0]}")

        cursor_dst.execute("SELECT COUNT(*) FROM usuarios")
        print(f"   Usuarios: {cursor_dst.fetchone()[0]}")

        print("\n🎯 El sistema está listo para usar con datos reales del 2025")
        print("=" * 70 + "\n")

        conn_src.close()
        conn_dst.close()

    except Exception as e:
        print(f"\n❌ Error general: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
