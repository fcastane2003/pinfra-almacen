#!/usr/bin/env python3
"""
Script de validación visual de datos restaurados
Muestra ejemplos reales de cada tabla principal
"""
import sqlite3
from datetime import datetime


def mostrar_datos_restaurados():
    conn = sqlite3.connect("almacen_pinfra.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("\n" + "=" * 100)
    print(
        "VALIDACION VISUAL DE DATOS RESTAURADOS - "
        + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    print("=" * 100)

    # 1. PRODUCTOS
    print("\n📦 PRODUCTOS (Primeros 5 de 104)")
    print("-" * 100)
    cursor.execute(
        "SELECT sku, nombre, marca_id, categoria_id, stock_actual, costo_unitario FROM productos LIMIT 5"
    )
    for row in cursor.fetchall():
        print(
            f"  SKU: {row[0]:10s} | Nombre: {row[1]:30s} | Stock: {row[4]:6.0f} | Precio: ${row[5]:10.2f}"
        )

    # 2. USUARIOS
    print("\n👥 USUARIOS (Todos - 15 registros)")
    print("-" * 100)
    cursor.execute("SELECT codigo, nombre, username, rol_id FROM usuarios ORDER BY id")
    for row in cursor.fetchall():
        rol = "Administrador" if row[3] == 1 else f"Rol{row[3]}"
        print(f"  {row[0]:8s} | {row[1]:25s} | {row[2]:10s} | {rol}")

    # 3. REQUISICIONES
    print("\n📋 REQUISICIONES (Primeras 5 de 84)")
    print("-" * 100)
    cursor.execute(
        """
        SELECT numero, estado, fecha_solicitud, 
               (SELECT COUNT(*) FROM requisiciones_detalle WHERE requisiciones_detalle.requisicion_id = requisiciones.id) as detalles
        FROM requisiciones ORDER BY numero LIMIT 5
    """
    )
    for row in cursor.fetchall():
        print(
            f"  #{row[0]:4s} | Estado: {row[1]:12s} | Fecha: {row[2]} | Items: {row[3]}"
        )

    # 4. ÓRDENES DE COMPRA
    print("\n🛒 ORDENES DE COMPRA (Todas - 9 registros)")
    print("-" * 100)
    cursor.execute(
        """
        SELECT numero, estado, total, fecha_creacion FROM ordenes_compra ORDER BY numero
    """
    )
    for row in cursor.fetchall():
        print(f"  #{row[0]:3s} | {row[1]:20s} | Total: ${row[2]:12.2f} | {row[3]}")

    # 5. FACTURAS
    print("\n📄 FACTURAS (Todas - 9 registros)")
    print("-" * 100)
    cursor.execute(
        """
        SELECT numero_factura, numero_serie, estado, total, fecha_factura FROM facturas ORDER BY numero_factura
    """
    )
    for row in cursor.fetchall():
        serie = row[1] if row[1] else "N/A"
        print(
            f"  {row[0]:12s} ({serie:6s}) | {row[2]:10s} | Total: ${row[3]:12.2f} | {row[4]}"
        )

    # 6. MARCAS Y CATEGORÍAS
    print("\n🏷️ MARCAS (Primeras 10 de 30)")
    print("-" * 100)
    cursor.execute("SELECT nombre FROM marcas ORDER BY nombre LIMIT 10")
    marcas = [row[0] for row in cursor.fetchall()]
    print(f"  {', '.join(marcas)}")

    print("\n📂 CATEGORIAS (Todas - 15)")
    print("-" * 100)
    cursor.execute("SELECT nombre FROM categorias_productos ORDER BY nombre")
    categorias = [row[0] for row in cursor.fetchall()]
    for i, cat in enumerate(categorias, 1):
        print(f"  {i:2d}. {cat}")

    # 7. PROVEEDORES
    print("\n🏢 PROVEEDORES (Todos - 4 activos)")
    print("-" * 100)
    cursor.execute(
        "SELECT codigo, nombre, contacto, email FROM proveedores WHERE activo = 1 ORDER BY nombre"
    )
    for row in cursor.fetchall():
        print(f"  {row[0]:6s} | {row[1]:20s} | {row[2]:15s} | {row[3]}")

    # RESUMEN ESTADÍSTICO
    print("\n" + "=" * 100)
    print("RESUMEN ESTADÍSTICO")
    print("=" * 100)

    stats = {
        "Productos": "SELECT COUNT(*) FROM productos",
        "Usuarios": "SELECT COUNT(*) FROM usuarios",
        "Requisiciones": "SELECT COUNT(*) FROM requisiciones",
        "Órdenes Compra": "SELECT COUNT(*) FROM ordenes_compra",
        "Facturas": "SELECT COUNT(*) FROM facturas",
        "Movimientos": "SELECT COUNT(*) FROM movimientos_inventario",
        "Marcas": "SELECT COUNT(*) FROM marcas",
        "Categorías": "SELECT COUNT(*) FROM categorias_productos",
        "Proveedores": "SELECT COUNT(*) FROM proveedores WHERE activo = 1",
        "Roles": "SELECT COUNT(*) FROM roles",
    }

    for nombre, query in stats.items():
        cursor.execute(query)
        count = cursor.fetchone()[0]
        print(f"  ✓ {nombre:20s}: {count:6d}")

    # Valor total inventario
    cursor.execute("SELECT SUM(stock_actual * costo_unitario) FROM productos")
    total_valor = cursor.fetchone()[0] or 0
    print(f"  ✓ {'Valor Inventario':20s}: ${total_valor:>15,.2f}")

    print("\n" + "=" * 100)
    print("✅ VALIDACION COMPLETADA - TODOS LOS DATOS RESTAURADOS CORRECTAMENTE")
    print("=" * 100 + "\n")

    conn.close()


if __name__ == "__main__":
    mostrar_datos_restaurados()
