#!/usr/bin/env python3
"""
AUDITORÍA COMPLETA DE LA BASE DE DATOS
Script para verificar integridad, estructura y datos
"""
import sys

sys.path.insert(0, ".")

from app import app, db
from src.models import Usuario, Producto, Requisicion, Area, Rol
from src.models.compras import OrdenCompra, Factura
from sqlalchemy import inspect, text, func

print("\n" + "=" * 80)
print("AUDITORÍA COMPLETA DE BASE DE DATOS - ALMACEN PINFRA")
print("=" * 80)

with app.app_context():
    try:
        # 1. VERIFICAR CONEXIÓN
        print("\n[1] VERIFICANDO CONEXIÓN A BASE DE DATOS...")
        result = db.session.execute(text("SELECT 1"))
        if result:
            print("    OK - Conexion establecida")

        # 2. CONTAR DATOS PRINCIPALES
        print("\n[2] INVENTARIO DE DATOS...")

        productos = db.session.query(Producto).count()
        requisiciones = db.session.query(Requisicion).count()
        usuarios = db.session.query(Usuario).count()
        ordenes_compra = db.session.query(OrdenCompra).count()

        try:
            facturas = db.session.query(Factura).count()
        except:
            facturas = 0

        print("    Productos: {} (esperado: 104)".format(productos))
        print("    Requisiciones: {} (esperado: 77)".format(requisiciones))
        print("    Usuarios: {} (esperado: 15)".format(usuarios))
        print("    Ordenes de Compra: {} (esperado: 9)".format(ordenes_compra))
        print("    Facturas: {} (esperado: 9)".format(facturas))

        # Verificar si los datos coinciden
        datos_ok = (
            productos == 104
            and requisiciones == 77
            and usuarios == 15
            and ordenes_compra == 9
            and facturas == 9
        )

        if datos_ok:
            print("\n    [RESULTADO] TODOS LOS DATOS COINCIDEN")
        else:
            print("\n    [ALERTA] Algunos datos NO coinciden")
            if productos != 104:
                print("      - Productos: {} / 104".format(productos))
            if requisiciones != 77:
                print("      - Requisiciones: {} / 77".format(requisiciones))
            if usuarios != 15:
                print("      - Usuarios: {} / 15".format(usuarios))
            if ordenes_compra != 9:
                print("      - Ordenes: {} / 9".format(ordenes_compra))
            if facturas != 9:
                print("      - Facturas: {} / 9".format(facturas))

        # 3. REQUISICIONES POR USUARIO
        print("\n[3] REQUISICIONES POR USUARIO...")
        print("    " + "-" * 60)

        req_por_usuario = db.session.execute(
            text(
                """
            SELECT u.username, u.nombre, COUNT(r.id) as cant_req
            FROM usuarios u
            LEFT JOIN requisiciones r ON u.id = r.solicitante_id
            GROUP BY u.id, u.username, u.nombre
            ORDER BY cant_req DESC
            """
            )
        ).fetchall()

        total_reqs = 0
        for username, nombre, cant in req_por_usuario:
            print("    {:<20} {:>30} : {} req".format(username, nombre, cant))
            total_reqs += cant

        print("    " + "-" * 60)
        print("    TOTAL: {} requisiciones".format(total_reqs))

        # 4. VERIFICAR ESTRUCTURA DE TABLAS
        print("\n[4] ESTRUCTURA DE TABLAS...")
        inspector = inspect(db.engine)

        tablas_esperadas = ["usuarios", "productos", "requisiciones", "ordenes_compra"]
        tablas_encontradas = inspector.get_table_names()

        print("    Tablas encontradas: {}".format(len(tablas_encontradas)))
        for tabla in tablas_esperadas:
            if tabla in tablas_encontradas:
                print("    OK - Tabla '{}' existe".format(tabla))
            else:
                print("    ERROR - Tabla '{}' NO EXISTE".format(tabla))

        # 5. VERIFICAR RELACIONES Y FOREIGN KEYS
        print("\n[5] RELACIONES (FOREIGN KEYS)...")

        # Requisiciones -> Usuario
        req_sin_usuario = db.session.execute(
            text("SELECT COUNT(*) FROM requisiciones WHERE solicitante_id IS NULL")
        ).scalar()

        if req_sin_usuario > 0:
            print(
                "    ALERTA - {} requisiciones sin solicitante asociado".format(
                    req_sin_usuario
                )
            )
        else:
            print("    OK - Todas las requisiciones tienen solicitante")

        # Productos -> Categoria
        prod_sin_categoria = db.session.execute(
            text("SELECT COUNT(*) FROM productos WHERE categoria_id IS NULL")
        ).scalar()

        if prod_sin_categoria > 0:
            print("    ALERTA - {} productos sin categoria".format(prod_sin_categoria))
        else:
            print("    OK - Todos los productos tienen categoria")

        # 6. VALIDACIONES DE INTEGRIDAD
        print("\n[6] VALIDACIONES DE INTEGRIDAD...")

        # Chequear usuarios duplicados
        usuarios_duplicados = db.session.execute(
            text(
                """
            SELECT username, COUNT(*) as cantidad
            FROM usuarios
            GROUP BY username
            HAVING COUNT(*) > 1
            """
            )
        ).fetchall()

        if usuarios_duplicados:
            print("    ALERTA - Usuarios duplicados encontrados:")
            for user, cant in usuarios_duplicados:
                print("      {}: {}".format(user, cant))
        else:
            print("    OK - No hay usuarios duplicados")

        # 7. ESTADÍSTICAS DE REQUISICIONES
        print("\n[7] ESTADÍSTICAS DE REQUISICIONES...")

        estados = db.session.execute(
            text(
                """
            SELECT estado, COUNT(*) as cantidad
            FROM requisiciones
            GROUP BY estado
            ORDER BY cantidad DESC
            """
            )
        ).fetchall()

        for estado, cantidad in estados:
            print("    {}: {}".format(estado if estado else "Sin estado", cantidad))

        # 8. RESUMEN FINAL
        print("\n[8] RESUMEN DE SALUD DE BASE DE DATOS...")
        print("    " + "=" * 60)

        checks = [
            ("Productos correcto", productos == 104),
            ("Requisiciones correcto", requisiciones == 77),
            ("Usuarios correcto", usuarios == 15),
            ("Ordenes de compra correcto", ordenes_compra == 9),
            ("Facturas correcto", facturas == 9),
            ("Sin requisiciones huerfanas", req_sin_usuario == 0),
            ("Sin productos sin categoria", prod_sin_categoria == 0),
            ("Sin usuarios duplicados", len(usuarios_duplicados) == 0),
        ]

        passed = sum(1 for _, ok in checks if ok)
        total = len(checks)

        for check, ok in checks:
            estado = "OK" if ok else "FALLO"
            print("    [{}] {}".format(estado, check))

        print("    " + "=" * 60)
        print("    RESULTADO FINAL: {}/{} verificaciones pasadas".format(passed, total))

        if passed == total:
            print("\n    LA BASE DE DATOS ESTA LISTA PARA FASE 2")
        else:
            print("\n    ADVERTENCIA - Algunas verificaciones fallaron")

    except Exception as e:
        print("ERROR: {}".format(str(e)))
        import traceback

        traceback.print_exc()

print("\n" + "=" * 80 + "\n")
