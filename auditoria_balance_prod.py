import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
c = conn.cursor()

productos = ["PROD-065", "PROD-074"]

for sku in productos:
    print(f"\n=== BALANCE DE INVENTARIO PARA {sku} ===")

    # Obtener ID del producto
    c.execute("SELECT id, nombre FROM productos WHERE sku=?", (sku,))
    prod = c.fetchone()
    if not prod:
        print(f"Producto {sku} no encontrado")
        continue
    pid, nombre = prod
    print(f"Nombre: {nombre}")

    # Stock actual
    c.execute("SELECT stock_actual FROM productos WHERE id=?", (pid,))
    stock_actual = c.fetchone()[0]
    print(f"Stock actual: {stock_actual}")

    # Movimientos
    c.execute(
        "SELECT tipo, SUM(cantidad) FROM movimientos_inventario WHERE producto_id=? GROUP BY tipo",
        (pid,),
    )
    movimientos = dict(c.fetchall())
    entrada = movimientos.get("ENTRADA", 0)
    inicial = movimientos.get("INVENTARIO_INICIAL", 0)
    salida = movimientos.get("SALIDA", 0)
    calculado = entrada + inicial - salida
    print(f"Entradas: {entrada}")
    print(f"Inventario inicial: {inicial}")
    print(f"Salidas: {salida}")
    print(f"Stock calculado: {calculado}")
    print(f"Diferencia: {stock_actual - calculado}")

    # Total entregado en requisiciones
    c.execute(
        """
        SELECT SUM(rd.cantidad_entregada)
        FROM requisiciones_detalle rd
        JOIN productos p ON p.id=rd.producto_id
        JOIN requisiciones r ON r.id=rd.requisicion_id
        WHERE p.sku=? AND r.estado='Entregada'
    """,
        (sku,),
    )
    total_entregado = c.fetchone()[0] or 0
    print(f"Total entregado en requisiciones: {total_entregado}")

conn.close()
