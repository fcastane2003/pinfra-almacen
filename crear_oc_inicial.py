#!/usr/bin/env python3
"""
Crea la OC-INICIAL para FIFO sin copiar datos existentes
"""

import sqlite3
from datetime import datetime

BD = r"instance\almacen_pinfra.db"

conn = sqlite3.connect(BD)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("\n🎯 CREANDO OC-INICIAL PARA FIFO...\n")

try:
    # Obtener todos los productos
    cursor.execute(
        "SELECT id, nombre, costo_unitario, stock_actual FROM productos ORDER BY id"
    )
    productos = cursor.fetchall()
    print(f"   ℹ️  Total de productos: {len(productos)}")

    # Crear proveedor INICIAL
    codigo_prov = "PROV-INICIAL"
    cursor.execute("SELECT id FROM proveedores WHERE codigo = ?", (codigo_prov,))
    proveedor = cursor.fetchone()

    if not proveedor:
        cursor.execute(
            """
            INSERT INTO proveedores 
            (codigo, nombre, contacto, email, telefono, activo, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                codigo_prov,
                "PROVEEDOR INICIAL - INVENTARIO BASE",
                "Sistema",
                "sistema@pinfra.com.mx",
                "000-0000",
                1,
                datetime.now(),
                datetime.now(),
            ),
        )
        proveedor_id = cursor.lastrowid
        print(f"   ✅ Proveedor INICIAL creado (ID: {proveedor_id})")
    else:
        proveedor_id = proveedor[0]
        print(f"   ℹ️  Proveedor INICIAL ya existe (ID: {proveedor_id})")

    # Calcular total y preparar detalles
    total_oc = 0
    detalles = []

    for prod in productos:
        prod_id = prod["id"]
        nombre = prod["nombre"]
        costo = float(prod["costo_unitario"])
        cantidad = int(prod["stock_actual"])

        if cantidad > 0:
            subtotal = cantidad * costo
            total_oc += subtotal
            detalles.append(
                {
                    "producto_id": prod_id,
                    "cantidad": cantidad,
                    "costo_unitario": costo,
                    "subtotal": subtotal,
                    "nombre": nombre,
                }
            )

    print(f"   ℹ️  Productos con stock a incluir: {len(detalles)}")
    print(f"   ℹ️  Total valor OC-INICIAL: ${total_oc:,.2f}")

    # Crear OC-INICIAL
    numero_oc = "OC-INICIAL"
    fecha_inicial = "2025-01-01T00:00:00"

    cursor.execute(
        """
        INSERT INTO ordenes_compra
        (numero, proveedor_id, estado, fecha_creacion, total, creado_por_id, creado_en, actualizado_en)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            numero_oc,
            proveedor_id,
            "Completada",
            fecha_inicial,
            total_oc,
            1,
            datetime.now(),
            datetime.now(),
        ),
    )

    oc_id = cursor.lastrowid
    print(f"   ✅ OC-INICIAL creada (ID: {oc_id})")

    # Insertar detalles
    for detalle in detalles:
        cursor.execute(
            """
            INSERT INTO ordenes_compra_detalle
            (orden_compra_id, producto_id, cantidad, costo_unitario, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?)
        """,
            (
                oc_id,
                detalle["producto_id"],
                detalle["cantidad"],
                detalle["costo_unitario"],
                datetime.now(),
                datetime.now(),
            ),
        )

    print(f"   ✅ {len(detalles)} detalles de OC-INICIAL creados")

    # Crear factura correspondiente
    cursor.execute(
        """
        INSERT INTO facturas
        (numero_factura, proveedor_id, orden_compra_id, estado, fecha_factura, fecha_recepcion, total, creado_en, actualizado_en)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
        (
            "FAC-INICIAL",
            proveedor_id,
            oc_id,
            "Pagada",
            fecha_inicial,
            fecha_inicial,
            total_oc,
            datetime.now(),
            datetime.now(),
        ),
    )

    factura_id = cursor.lastrowid
    print(f"   ✅ FAC-INICIAL creada (ID: {factura_id})")

    # Crear detalles de factura
    for detalle in detalles:
        cursor.execute(
            """
            INSERT INTO facturas_detalle
            (factura_id, producto_id, cantidad, precio_unitario, monto, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                factura_id,
                detalle["producto_id"],
                detalle["cantidad"],
                detalle["costo_unitario"],
                detalle["cantidad"] * detalle["costo_unitario"],
                datetime.now(),
                datetime.now(),
            ),
        )

    print(f"   ✅ {len(detalles)} detalles de FAC-INICIAL creados")

    # Crear lotes FIFO
    print(f"   ℹ️  Creando lotes FIFO...")
    lotes_creados = 0

    for detalle in detalles:
        codigo_lote = f"INICIAL-{detalle['producto_id']}"
        cursor.execute(
            """
            INSERT INTO lotes
            (codigo_lote, producto_id, cantidad_inicial, cantidad_disponible, 
             costo_unitario, fecha_entrada, origen, referencia_id, creado_por_id, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                codigo_lote,
                detalle["producto_id"],
                detalle["cantidad"],
                detalle["cantidad"],
                detalle["costo_unitario"],
                fecha_inicial,
                "OC",
                oc_id,
                1,
                datetime.now(),
                datetime.now(),
            ),
        )
        lotes_creados += 1

    print(f"   ✅ {lotes_creados} lotes FIFO creados")

    # Confirmar cambios
    conn.commit()

    print("\n" + "=" * 70)
    print("  ✅ OC-INICIAL CREADA EXITOSAMENTE")
    print("=" * 70)
    print(f"\n📋 RESUMEN:")
    print(f"   - Número OC: OC-INICIAL")
    print(f"   - Número Factura: FAC-INICIAL")
    print(f"   - Productos: {len(detalles)}")
    print(f"   - Total: ${total_oc:,.2f}")
    print(f"   - Lotes FIFO: {lotes_creados}")
    print(f"\n🎯 El sistema está listo con FIFO configurado\n")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback

    traceback.print_exc()
    conn.rollback()

finally:
    conn.close()
