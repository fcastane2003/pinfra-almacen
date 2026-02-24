import sqlite3
from datetime import datetime


def validar_movimiento_requisicion(req_id, prod_id, cantidad_salida):
    """
    Valida que no exista un movimiento de salida previo para la misma requisición/producto
    """
    conn = sqlite3.connect("instance/almacen_pinfra.db")
    c = conn.cursor()

    try:
        # Verificar si ya existe un movimiento de salida para esta requisición/producto
        c.execute(
            """
            SELECT COUNT(*), SUM(cantidad)
            FROM movimientos_inventario
            WHERE referencia_tipo = 'requisicion'
            AND referencia_id = ?
            AND producto_id = ?
            AND tipo = 'SALIDA'
        """,
            (req_id, prod_id),
        )

        count, total_existente = c.fetchone()

        if count > 0:
            print(
                f"⚠️  ADVERTENCIA: Ya existe movimiento de salida para requisición {req_id}, producto {prod_id}"
            )
            print(f"   Movimientos existentes: {count}, Total: {total_existente}")
            print(f"   Nuevo movimiento solicitado: {cantidad_salida}")

            # Obtener detalles de la requisición
            c.execute(
                """
                SELECT r.numero, rd.cantidad_entregada, p.nombre
                FROM requisiciones r
                JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
                JOIN productos p ON rd.producto_id = p.id
                WHERE r.id = ? AND rd.producto_id = ?
            """,
                (req_id, prod_id),
            )

            req_info = c.fetchone()
            if req_info:
                req_numero, cant_entregada, prod_nombre = req_info
                print(f"   Requisición: {req_numero}, Producto: {prod_nombre}")
                print(f"   Cantidad entregada: {cant_entregada}")

                if total_existente >= cant_entregada:
                    print(
                        "❌ ERROR: No se puede crear movimiento adicional. Ya se alcanzó la cantidad entregada."
                    )
                    return False
                else:
                    restante = cant_entregada - total_existente
                    if cantidad_salida > restante:
                        print(
                            f"❌ ERROR: Cantidad excesiva. Solo se pueden mover {restante} unidades más."
                        )
                        return False

        return True

    finally:
        conn.close()


def validar_movimiento_factura(fact_id, prod_id, cantidad_entrada):
    """
    Valida que no exista un movimiento de entrada previo para la misma factura/producto
    """
    conn = sqlite3.connect("instance/almacen_pinfra.db")
    c = conn.cursor()

    try:
        # Verificar si ya existe un movimiento de entrada para esta factura/producto
        c.execute(
            """
            SELECT COUNT(*), SUM(cantidad)
            FROM movimientos_inventario
            WHERE referencia_tipo = 'factura'
            AND referencia_id = ?
            AND producto_id = ?
            AND tipo = 'ENTRADA'
        """,
            (fact_id, prod_id),
        )

        count, total_existente = c.fetchone()

        if count > 0:
            print(
                f"⚠️  ADVERTENCIA: Ya existe movimiento de entrada para factura {fact_id}, producto {prod_id}"
            )
            print(f"   Movimientos existentes: {count}, Total: {total_existente}")
            print(f"   Nuevo movimiento solicitado: {cantidad_entrada}")

            # Obtener detalles de la factura
            c.execute(
                """
                SELECT f.numero_factura, fd.cantidad, p.nombre
                FROM facturas f
                JOIN facturas_detalle fd ON f.id = fd.factura_id
                JOIN productos p ON fd.producto_id = p.id
                WHERE f.id = ? AND fd.producto_id = ?
            """,
                (fact_id, prod_id),
            )

            fact_info = c.fetchone()
            if fact_info:
                fact_numero, cant_facturada, prod_nombre = fact_info
                print(f"   Factura: {fact_numero}, Producto: {prod_nombre}")
                print(f"   Cantidad facturada: {cant_facturada}")

                if total_existente >= cant_facturada:
                    print(
                        "❌ ERROR: No se puede crear movimiento adicional. Ya se alcanzó la cantidad facturada."
                    )
                    return False

        return True

    finally:
        conn.close()


def registrar_movimiento_inventario(
    tipo,
    producto_id,
    cantidad,
    referencia_tipo,
    referencia_id,
    usuario_id=None,
    observaciones="",
):
    """
    Función segura para registrar movimientos de inventario con validaciones
    """
    print(
        f"📝 Registrando movimiento: {tipo} - Producto: {producto_id} - Cantidad: {cantidad}"
    )
    print(f"   Referencia: {referencia_tipo} {referencia_id}")

    # Validaciones previas
    if tipo == "SALIDA" and referencia_tipo == "requisicion":
        if not validar_movimiento_requisicion(referencia_id, producto_id, cantidad):
            print("❌ REGISTRO CANCELADO: Validación fallida")
            return False

    elif tipo == "ENTRADA" and referencia_tipo == "factura":
        if not validar_movimiento_factura(referencia_id, producto_id, cantidad):
            print("❌ REGISTRO CANCELADO: Validación fallida")
            return False

    # Registrar el movimiento
    conn = sqlite3.connect("instance/almacen_pinfra.db")
    c = conn.cursor()

    try:
        c.execute(
            """
            INSERT INTO movimientos_inventario
            (tipo, producto_id, cantidad, referencia_tipo, referencia_id,
             usuario_id, observaciones, fecha, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                tipo,
                producto_id,
                cantidad,
                referencia_tipo,
                referencia_id,
                usuario_id,
                observaciones,
                datetime.now(),
                datetime.now(),
                datetime.now(),
            ),
        )

        # Actualizar stock del producto
        if tipo == "ENTRADA":
            c.execute(
                """
                UPDATE productos
                SET stock_actual = stock_actual + ?, actualizado_en = ?
                WHERE id = ?
            """,
                (cantidad, datetime.now(), producto_id),
            )
        elif tipo == "SALIDA":
            c.execute(
                """
                UPDATE productos
                SET stock_actual = stock_actual - ?, actualizado_en = ?
                WHERE id = ?
            """,
                (cantidad, datetime.now(), producto_id),
            )

        conn.commit()
        print("✅ Movimiento registrado exitosamente")
        return True

    except Exception as e:
        conn.rollback()
        print(f"❌ ERROR al registrar movimiento: {e}")
        return False

    finally:
        conn.close()


# Función de auditoría preventiva
def auditoria_preventiva():
    """
    Ejecuta verificaciones preventivas para detectar problemas potenciales
    """
    print("🛡️  AUDITORÍA PREVENTIVA - VERIFICACIONES DE INTEGRIDAD")
    print("=" * 60)

    conn = sqlite3.connect("instance/almacen_pinfra.db")
    c = conn.cursor()

    try:
        # 1. Verificar movimientos duplicados
        print("1. Verificando movimientos duplicados...")
        c.execute(
            """
            SELECT COUNT(*) FROM (
                SELECT referencia_tipo, referencia_id, producto_id, tipo, COUNT(*) as cnt
                FROM movimientos_inventario
                GROUP BY referencia_tipo, referencia_id, producto_id, tipo
                HAVING cnt > 1
            )
        """
        )
        duplicados = c.fetchone()[0]
        print(f"   Movimientos duplicados encontrados: {duplicados}")

        # 2. Verificar salidas excesivas
        print("2. Verificando salidas excesivas...")
        c.execute(
            """
            SELECT COUNT(*) FROM movimientos_inventario mi
            JOIN requisiciones r ON mi.referencia_id = r.id
            JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id AND mi.producto_id = rd.producto_id
            WHERE mi.referencia_tipo = 'requisicion'
            AND mi.tipo = 'SALIDA'
            AND r.estado = 'Entregada'
            AND mi.cantidad > rd.cantidad_entregada
        """
        )
        salidas_excesivas = c.fetchone()[0]
        print(f"   Salidas excesivas encontradas: {salidas_excesivas}")

        # 3. Verificar stocks negativos
        print("3. Verificando stocks negativos...")
        c.execute("SELECT COUNT(*) FROM productos WHERE stock_actual < 0")
        stocks_negativos = c.fetchone()[0]
        print(f"   Productos con stock negativo: {stocks_negativos}")

        # 4. Verificar consistencia de balances
        print("4. Verificando consistencia de balances...")
        productos_inconsistentes = 0

        c.execute("SELECT id FROM productos")
        productos = c.fetchall()

        for (prod_id,) in productos:
            # Calcular balance esperado
            c.execute(
                "SELECT SUM(cantidad) FROM movimientos_inventario WHERE producto_id = ? AND tipo = 'INVENTARIO_INICIAL'",
                (prod_id,),
            )
            inicial = c.fetchone()[0] or 0

            c.execute(
                """
                SELECT SUM(mi.cantidad)
                FROM movimientos_inventario mi
                JOIN facturas f ON mi.referencia_id = f.id
                WHERE mi.producto_id = ? AND mi.tipo = 'ENTRADA' AND f.estado = 'Completada'
            """,
                (prod_id,),
            )
            entradas = c.fetchone()[0] or 0

            c.execute(
                """
                SELECT SUM(mi.cantidad)
                FROM movimientos_inventario mi
                JOIN requisiciones r ON mi.referencia_id = r.id
                WHERE mi.producto_id = ? AND mi.tipo = 'SALIDA' AND r.estado = 'Entregada'
            """,
                (prod_id,),
            )
            salidas = c.fetchone()[0] or 0

            c.execute(
                "SELECT SUM(cantidad) FROM movimientos_inventario WHERE producto_id = ? AND tipo = 'AJUSTE'",
                (prod_id,),
            )
            ajustes = c.fetchone()[0] or 0

            esperado = inicial + entradas - salidas + ajustes

            c.execute("SELECT stock_actual FROM productos WHERE id = ?", (prod_id,))
            actual = c.fetchone()[0] or 0

            if abs(actual - esperado) > 0.01:
                productos_inconsistentes += 1

        print(f"   Productos con balances inconsistentes: {productos_inconsistentes}")

        # Resultado final
        print("\n" + "=" * 60)
        if (
            duplicados == 0
            and salidas_excesivas == 0
            and stocks_negativos == 0
            and productos_inconsistentes == 0
        ):
            print("✅ AUDITORÍA PREVENTIVA: SISTEMA SALUDABLE")
        else:
            print("⚠️  AUDITORÍA PREVENTIVA: PROBLEMAS DETECTADOS")
            print("   Se recomienda ejecutar correcciones inmediatamente.")

    finally:
        conn.close()


if __name__ == "__main__":
    print("🛡️  SISTEMA DE VALIDACIONES PREVENTIVAS PARA INVENTARIO")
    print("=" * 60)
    print("Este módulo proporciona funciones para:")
    print("  - Validar movimientos antes de registrar")
    print("  - Prevenir duplicados y movimientos excesivos")
    print("  - Ejecutar auditorías preventivas")
    print("=" * 60)

    # Ejecutar auditoría preventiva
    auditoria_preventiva()
