#!/usr/bin/env python3
import sqlite3
import glob
import os
from datetime import datetime

ROOT = os.getcwd()
DRY_DIR = os.path.join(ROOT, "respaldos")


def latest_dryrun():
    files = glob.glob(os.path.join(DRY_DIR, "almacen_pinfra_dryrun_*.db"))
    if not files:
        return None
    return max(files, key=os.path.getmtime)


def run_checks(db_path):
    print("Usando DB:", db_path)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    def scalar(q, params=()):
        try:
            cur.execute(q, params)
            r = cur.fetchone()
            return r[0] if r else None
        except Exception as e:
            return f"ERR: {e}"

    print("\n1) Checks de claves foráneas (filas huérfanas):")
    fks = [
        (
            "requisiciones_detalle.producto_id",
            "requisiciones_detalle",
            "producto_id",
            "productos",
            "id",
        ),
        (
            "requisiciones_detalle.requisicion_id",
            "requisiciones_detalle",
            "requisicion_id",
            "requisiciones",
            "id",
        ),
        (
            "requisiciones_detalle_lotes.lote_id",
            "requisiciones_detalle_lotes",
            "lote_id",
            "lotes",
            "id",
        ),
        ("lotes.producto_id", "lotes", "producto_id", "productos", "id"),
        (
            "productos.unidad_medida_id",
            "productos",
            "unidad_medida_id",
            "unidades_medida",
            "id",
        ),
        (
            "movimientos_inventario.producto_id",
            "movimientos_inventario",
            "producto_id",
            "productos",
            "id",
        ),
        (
            "ordenes_compra_detalle.producto_id",
            "ordenes_compra_detalle",
            "producto_id",
            "productos",
            "id",
        ),
        (
            "facturas_detalle.producto_id",
            "facturas_detalle",
            "producto_id",
            "productos",
            "id",
        ),
    ]
    for name, table, col, ref_table, ref_col in fks:
        q = f"SELECT COUNT(*) FROM {table} WHERE {col} IS NOT NULL AND {col} NOT IN (SELECT {ref_col} FROM {ref_table})"
        v = scalar(q)
        print(f" - {name}: {v} filas huérfanas")

    print("\n2) Duplicados y valores inválidos:")
    dup_skus_q = "SELECT sku, COUNT(*) FROM productos WHERE sku IS NOT NULL GROUP BY sku HAVING COUNT(*)>1"
    try:
        cur.execute(dup_skus_q)
        dups = cur.fetchall()
        if dups:
            print("Productos con SKU duplicado:")
            for sku, c in dups:
                print(f"  SKU={sku}  count={c}")
        else:
            print(" - No hay SKUs duplicados detectados")
    except Exception as e:
        print(" - Error chequeando duplicados:", e)

    null_codigo = scalar(
        "SELECT COUNT(*) FROM unidades_medida WHERE codigo IS NULL OR TRIM(codigo) = ''"
    )
    print(f" - unidades_medida.codigo NULL/empty: {null_codigo}")

    null_costo = scalar("SELECT COUNT(*) FROM productos WHERE costo_unitario IS NULL")
    print(f" - productos con costo_unitario NULL: {null_costo}")

    print(
        "\n3) Comparación sumas por producto (requisiciones_detalle vs movimientos_inventario) — top 10 discrepancias"
    )
    try:
        cur.execute(
            """
            SELECT p.id, p.sku, p.nombre,
                   IFNULL((SELECT SUM(rd.cantidad_entregada) FROM requisiciones_detalle rd WHERE rd.producto_id = p.id),0) as total_requisiciones,
                   IFNULL((SELECT SUM(m.cantidad) FROM movimientos_inventario m WHERE m.producto_id = p.id),0) as total_movimientos
            FROM productos p
        """
        )
        diffs = []
        for row in cur.fetchall():
            pid, sku, nombre, tot_req, tot_mov = row
            diff = abs((tot_req or 0) - (tot_mov or 0))
            diffs.append((diff, pid, sku, nombre, tot_req, tot_mov))
        diffs.sort(reverse=True, key=lambda x: x[0])
        for diff, pid, sku, nombre, tot_req, tot_mov in diffs[:10]:
            print(
                f" - prod {pid} {sku} | req={tot_req} mov={tot_mov} diff={diff} -- {nombre}"
            )
    except Exception as e:
        print(" - Error comparando sumas:", e)

    print("\n4) Muestras de filas problemáticas (si existen):")
    # muestra algunos huérfanos
    for name, table, col, ref_table, ref_col in fks[:4]:
        q = f"SELECT {col} FROM {table} WHERE {col} IS NOT NULL AND {col} NOT IN (SELECT {ref_col} FROM {ref_table}) LIMIT 5"
        try:
            cur.execute(q)
            rows = cur.fetchall()
            if rows:
                print(f" - Muestra huérfanos en {table}.{col}: {rows}")
        except Exception:
            pass

    conn.close()
    print("\nChecks finalizados:", datetime.now())


if __name__ == "__main__":
    db = latest_dryrun()
    if not db:
        print("No se encontró dry-run DB en", DRY_DIR)
        raise SystemExit(1)
    run_checks(db)
