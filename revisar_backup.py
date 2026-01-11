#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sqlite3
import json
from datetime import datetime

# Conectar al respaldo más completo
db_path = r"c:\Users\francisco.castaneda\almacen-pinfra\backups\almacen_pinfra_COMPLETO_20260108_085029.db"

try:
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("\n" + "=" * 80)
    print("REVISION DE DATOS REALES EN BACKUP DB")
    print(f"Archivo: {db_path.split(chr(92))[-1]}")
    print("=" * 80)

    # 1. PRODUCTOS
    print("\n" + "─" * 80)
    print("1. PRODUCTOS")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM productos")
    producto_count = cursor.fetchone()["cnt"]
    print(f"\nTotal de productos: {producto_count}")

    cursor.execute(
        """
        SELECT sku, nombre, marca_id, categoria_id, stock_actual, costo_unitario
        FROM productos 
        LIMIT 5
    """
    )
    productos = cursor.fetchall()
    print("\nPrimeros 5 productos:")
    for i, p in enumerate(productos, 1):
        print(f"  {i}. SKU: {p['sku']}")
        print(f"     Nombre: {p['nombre']}")
        print(f"     Stock: {p['stock_actual']}")
        print(f"     Costo: ${p['costo_unitario']}")
        print()

    # 2. USUARIOS
    print("─" * 80)
    print("2. USUARIOS")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM usuarios")
    usuario_count = cursor.fetchone()["cnt"]
    print(f"\nTotal de usuarios: {usuario_count}")

    cursor.execute(
        """
        SELECT id, username, nombre, email, rol_id
        FROM usuarios
        LIMIT 8
    """
    )
    usuarios = cursor.fetchall()
    print("\nUsuarios en el sistema:")
    for i, u in enumerate(usuarios, 1):
        print(f"  {i}. {u['nombre']} (username: {u['username']})")
        print(f"     Email: {u['email']}")
        print(f"     Rol ID: {u['rol_id']}")

    # 3. REQUISICIONES
    print("\n" + "─" * 80)
    print("3. REQUISICIONES")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM requisiciones")
    req_count = cursor.fetchone()["cnt"]
    print(f"\nTotal de requisiciones: {req_count}")

    cursor.execute(
        """
        SELECT numero, solicitante_id, estado, fecha_solicitud, observaciones
        FROM requisiciones
        LIMIT 5
    """
    )
    requisiciones = cursor.fetchall()
    print("\nPrimeras 5 requisiciones:")
    for i, r in enumerate(requisiciones, 1):
        print(f"  {i}. Número: {r['numero']}")
        print(f"     Solicitante ID: {r['solicitante_id']}")
        print(f"     Estado: {r['estado']}")
        print(f"     Fecha: {r['fecha_solicitud']}")
        if r["observaciones"]:
            print(f"     Observaciones: {r['observaciones'][:60]}...")
        print()

    # 4. ORDENES DE COMPRA
    print("─" * 80)
    print("4. ORDENES DE COMPRA / FACTURAS")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM orden_compra")
    oc_count = cursor.fetchone()["cnt"]
    print(f"\nTotal de órdenes de compra: {oc_count}")

    cursor.execute(
        """
        SELECT numero, proveedor_id, estado, fecha_creacion, monto_total
        FROM orden_compra
        LIMIT 5
    """
    )
    ordenes = cursor.fetchall()
    print("\nPrimeras 5 órdenes de compra:")
    for i, o in enumerate(ordenes, 1):
        print(f"  {i}. Número: {o['numero']}")
        print(f"     Proveedor ID: {o['proveedor_id']}")
        print(f"     Estado: {o['estado']}")
        print(f"     Fecha: {o['fecha_creacion']}")
        print(f"     Monto: ${o['monto_total']}")
        print()

    # 5. PROVEEDORES
    print("─" * 80)
    print("5. PROVEEDORES")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM proveedores")
    prov_count = cursor.fetchone()["cnt"]
    print(f"\nTotal de proveedores: {prov_count}")

    cursor.execute(
        """
        SELECT codigo, nombre, contacto, telefono, ciudad
        FROM proveedores
        LIMIT 5
    """
    )
    proveedores = cursor.fetchall()
    print("\nPrimeros 5 proveedores:")
    for i, pv in enumerate(proveedores, 1):
        print(f"  {i}. {pv['nombre']}")
        print(f"     Código: {pv['codigo']}")
        print(f"     Contacto: {pv['contacto']}")
        print(f"     Teléfono: {pv['telefono']}")
        print(f"     Ciudad: {pv['ciudad']}")
        print()

    # 6. CATEGORIAS Y MARCAS
    print("─" * 80)
    print("6. CATEGORIAS Y MARCAS")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM categorias_productos")
    cat_count = cursor.fetchone()["cnt"]
    cursor.execute("SELECT COUNT(*) as cnt FROM marcas")
    marca_count = cursor.fetchone()["cnt"]

    print(f"Total de categorías: {cat_count}")
    print(f"Total de marcas: {marca_count}")

    cursor.execute("SELECT nombre FROM categorias_productos LIMIT 10")
    cats = cursor.fetchall()
    print("\nCategorías:")
    for cat in cats:
        print(f"  - {cat['nombre']}")

    # 7. UBICACIONES FIFO
    print("\n" + "─" * 80)
    print("7. UBICACIONES FIFO")
    print("─" * 80)
    cursor.execute("SELECT COUNT(*) as cnt FROM ubicaciones_fifo")
    ub_count = cursor.fetchone()["cnt"]
    print(f"\nTotal de ubicaciones FIFO: {ub_count}")

    cursor.execute(
        """
        SELECT codigo, zona, pasillo, estante, posicion
        FROM ubicaciones_fifo
        LIMIT 10
    """
    )
    ubicaciones = cursor.fetchall()
    print("\nPrimeras 10 ubicaciones:")
    for i, ub in enumerate(ubicaciones, 1):
        print(
            f"  {i}. {ub['codigo']} (Zona: {ub['zona']}, Pasillo: {ub['pasillo']}, Estante: {ub['estante']}, Posición: {ub['posicion']})"
        )

    # 8. RESUMEN ESTADISTICO
    print("\n" + "=" * 80)
    print("RESUMEN ESTADISTICO")
    print("=" * 80)

    cursor.execute(
        """
        SELECT 
            (SELECT COUNT(*) FROM productos) as productos,
            (SELECT COUNT(*) FROM usuarios) as usuarios,
            (SELECT COUNT(*) FROM requisiciones) as requisiciones,
            (SELECT COUNT(*) FROM orden_compra) as ordenes,
            (SELECT COUNT(*) FROM proveedores) as proveedores,
            (SELECT COUNT(*) FROM ubicaciones_fifo) as ubicaciones,
            (SELECT COUNT(*) FROM categorias_productos) as categorias,
            (SELECT COUNT(*) FROM marcas) as marcas
    """
    )
    stats = cursor.fetchone()

    print(f"\n✓ Productos:           {stats['productos']:>6}")
    print(f"✓ Usuarios:            {stats['usuarios']:>6}")
    print(f"✓ Requisiciones:       {stats['requisiciones']:>6}")
    print(f"✓ Órdenes de Compra:   {stats['ordenes']:>6}")
    print(f"✓ Proveedores:         {stats['proveedores']:>6}")
    print(f"✓ Ubicaciones FIFO:    {stats['ubicaciones']:>6}")
    print(f"✓ Categorías:          {stats['categorias']:>6}")
    print(f"✓ Marcas:              {stats['marcas']:>6}")

    print("\n" + "=" * 80)

    conn.close()

except Exception as e:
    print(f"[ERROR] {str(e)}")
    import traceback

    traceback.print_exc()
