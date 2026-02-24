#!/usr/bin/env python
"""
AUDITORÍA EXHAUSTIVA DE TRAZABILIDAD DE PRODUCTOS
Verifica:
1. Sintaxis y campos en tablas de modelos
2. Consistencia de nombres de columnas
3. Relaciones entre tablas
4. Datos inconsistentes
5. Errores en reportes
"""

from app import db, create_app
from src.models.inventario import Producto, Lote, MovimientoInventario
from src.models.compras import (
    OrdenCompra,
    OrdenCompraDetalle,
    Factura,
    FacturaDetalle,
    Proveedor,
)
from src.models.requisiciones import (
    Requisicion,
    RequisicionDetalle,
    RequisicionDetalleLote,
)
from src.models.reportes import ReporteValuacionInventario, HistorialConsumoLote
from sqlalchemy import inspect, func, text
import json
from datetime import datetime

app = create_app()


def auditar_estructura_tablas():
    """Audita la estructura de todas las tablas"""
    print("\n" + "=" * 80)
    print("1. AUDITORÍA DE ESTRUCTURA DE TABLAS Y CAMPOS")
    print("=" * 80)

    modelos = [
        ("Producto", Producto),
        ("Lote", Lote),
        ("MovimientoInventario", MovimientoInventario),
        ("OrdenCompra", OrdenCompra),
        ("OrdenCompraDetalle", OrdenCompraDetalle),
        ("Factura", Factura),
        ("FacturaDetalle", FacturaDetalle),
        ("Proveedor", Proveedor),
        ("Requisicion", Requisicion),
        ("RequisicionDetalle", RequisicionDetalle),
        ("RequisicionDetalleLote", RequisicionDetalleLote),
        ("ReporteValuacionInventario", ReporteValuacionInventario),
        ("HistorialConsumoLote", HistorialConsumoLote),
    ]

    problemas = []

    for nombre_modelo, modelo in modelos:
        print(f"\n[*] Analizando {nombre_modelo}...")
        mapper = inspect(modelo)

        print(f"    Tabla: {mapper.mapped_table.name}")
        print(f"    Columnas ({len(mapper.columns)}):")

        for col in mapper.columns:
            tipo = str(col.type)
            nullable = "NULL" if col.nullable else "NOT NULL"
            default = f" DEFAULT={col.default.arg}" if col.default else ""
            print(f"      - {col.name:30} {tipo:20} {nullable:10}{default}")

            # Validar convenciones de nombres
            if col.name.isupper() and col.name != col.name.upper():
                problemas.append(
                    f"{nombre_modelo}.{col.name}: Inconsistencia en mayúsculas"
                )

            # Verificar tipos de datos
            if (
                "String" in tipo
                and col.type.length is None
                and col.name != "observaciones"
            ):
                problemas.append(
                    f"{nombre_modelo}.{col.name}: String sin límite de longitud"
                )

        # Relaciones
        if mapper.relationships:
            print(f"    Relaciones ({len(mapper.relationships)}):")
            for rel_name, rel in mapper.relationships.items():
                print(f"      - {rel_name} -> {rel.mapper.mapped_table.name}")

    return problemas


def auditar_integridad_datos():
    """Audita la integridad de los datos"""
    print("\n" + "=" * 80)
    print("2. AUDITORÍA DE INTEGRIDAD DE DATOS")
    print("=" * 80)

    problemas = []

    with app.app_context():
        # Verificar productos sin SKU
        productos_sin_sku = Producto.query.filter(Producto.sku.is_(None)).count()
        if productos_sin_sku > 0:
            problemas.append(f"⚠️  {productos_sin_sku} productos sin SKU")
            print(f"⚠️  {productos_sin_sku} productos sin SKU")

        # Verificar órdenes de compra
        ordenes = OrdenCompra.query.all()
        print(f"\n[*] Órdenes de Compra: {len(ordenes)}")

        for orden in ordenes:
            print(
                f"    ID={orden.id:2} | Número={orden.numero:20} | Fecha={orden.fecha_creacion} | Detalles={len(orden.detalles)}"
            )

            # Verificar detalles con cantidad 0
            detalles_cero = [d for d in orden.detalles if d.cantidad == 0]
            if detalles_cero:
                problemas.append(
                    f"⚠️  OrdenCompra {orden.numero}: {len(detalles_cero)} detalles con cantidad=0"
                )

        # Verificar requisiciones
        print(f"\n[*] Requisiciones: Total = {Requisicion.query.count()}")

        requisiciones_sin_estado = Requisicion.query.filter(
            Requisicion.estado.is_(None)
        ).count()
        if requisiciones_sin_estado > 0:
            problemas.append(f"⚠️  {requisiciones_sin_estado} requisiciones sin estado")
            print(f"⚠️  {requisiciones_sin_estado} requisiciones sin estado")

        # Estado de requisiciones
        estados = (
            db.session.query(Requisicion.estado, func.count(Requisicion.id))
            .group_by(Requisicion.estado)
            .all()
        )

        for estado, count in estados:
            print(f"    {estado:15} = {count}")

        # Verificar inconsistencias en movimientos de inventario
        print(
            f"\n[*] Movimientos de Inventario: Total = {MovimientoInventario.query.count()}"
        )

        movimientos_tipos = (
            db.session.query(
                MovimientoInventario.tipo, func.count(MovimientoInventario.id)
            )
            .group_by(MovimientoInventario.tipo)
            .all()
        )

        for tipo, count in movimientos_tipos:
            print(f"    {tipo:20} = {count}")

        # Verificar lotes
        print(f"\n[*] Lotes: Total = {Lote.query.count()}")

        lotes_cero = Lote.query.filter(Lote.cantidad_disponible == 0).count()
    return problemas


def auditar_trazabilidad():
    """Audita la trazabilidad completa de un producto"""
    print("\n" + "=" * 80)
    print("3. AUDITORÍA DE TRAZABILIDAD DE PRODUCTOS")
    print("=" * 80)

    problemas = []

    with app.app_context():
        # Tomar algunos productos para auditar
        productos_auditados = Producto.query.limit(5).all()

        for producto in productos_auditados:
            print(f"\n[*] Producto: {producto.sku} - {producto.nombre}")
            print(f"    Stock Actual (BD): {float(producto.stock_actual)}")

            # Entrada por OC-INICIAL (ID=10)
            oc_inicial = (
                db.session.query(func.sum(OrdenCompraDetalle.cantidad))
                .filter(
                    OrdenCompraDetalle.producto_id == producto.id,
                    OrdenCompraDetalle.orden_compra_id == 10,
                )
                .scalar()
                or 0
            )
            print(f"    + OC-INICIAL:              {float(oc_inicial)}")

            # Entrada por OC/Facturas (ID!=10)
            oc_facturas = (
                db.session.query(func.sum(OrdenCompraDetalle.cantidad))
                .filter(
                    OrdenCompraDetalle.producto_id == producto.id,
                    OrdenCompraDetalle.orden_compra_id != 10,
                )
                .scalar()
                or 0
            )
            print(f"    + OC/Facturas:             {float(oc_facturas)}")

            # Requisiciones entregadas
            req_entregada = (
                db.session.query(func.sum(RequisicionDetalle.cantidad_entregada))
                .join(Requisicion, Requisicion.id == RequisicionDetalle.requisicion_id)
                .filter(
                    RequisicionDetalle.producto_id == producto.id,
                    Requisicion.estado == "Entregada",
                )
                .scalar()
                or 0
            )
            print(f"    - Requisiciones Entregadas: {float(req_entregada)}")

            # Cálculo: Entrada - Salida = Stock
            total_entrada = float(oc_inicial) + float(oc_facturas)
            stock_calculado = total_entrada - float(req_entregada)
            stock_real = float(producto.stock_actual)

            print(f"\n    CÁLCULO:")
            print(
                f"    {float(oc_inicial)} + {float(oc_facturas)} - {float(req_entregada)} = {stock_calculado}"
            )
            print(f"    Stock en BD: {stock_real}")

            diferencia = abs(stock_calculado - stock_real)
            if diferencia > 0.01:
                problemas.append(
                    f"⚠️  {producto.sku}: Discrepancia de {diferencia} unidades (Calculado: {stock_calculado}, Real: {stock_real})"
                )
                print(f"    ❌ DISCREPANCIA: {diferencia}")
            else:
                print(f"    ✅ CORRECTO")

    return problemas


def auditar_reportes():
    """Audita los reportes generados"""
    print("\n" + "=" * 80)
    print("4. AUDITORÍA DE REPORTES")
    print("=" * 80)

    problemas = []

    with app.app_context():
        # Verificar ReporteValuacionInventario
        reportes = ReporteValuacionInventario.query.all()
        print(f"\n[*] Reportes de Valuación: {len(reportes)}")

        if len(reportes) == 0:
            print("    ⚠️  NO HAY REPORTES GENERADOS")
        else:
            # Verificar consistencia de valores
            for reporte in reportes[:3]:  # Revisar los primeros 3
                print(f"\n    Producto ID: {reporte.producto_id}")
                print(
                    f"    - PEPS:  Valor={reporte.valor_peps}, Cantidad={reporte.cantidad_peps}"
                )
                print(
                    f"    - LIFO:  Valor={reporte.valor_lifo}, Cantidad={reporte.cantidad_lifo}"
                )
                print(
                    f"    - Promedio: Valor={reporte.valor_promedio}, Cantidad={reporte.cantidad_promedio}"
                )

                # Validar que cantidades sean positivas
                if (
                    reporte.cantidad_peps < 0
                    or reporte.cantidad_lifo < 0
                    or reporte.cantidad_promedio < 0
                ):
                    problemas.append(f"⚠️  ReporteID {reporte.id}: Cantidades negativas")

        # Verificar historial de consumo
        historiales = HistorialConsumoLote.query.count()
        print(f"\n[*] Histórico de Consumo de Lotes: {historiales}")

    return problemas


def auditar_sintaxis_reportes():
    """Audita la sintaxis de los scripts de reportes"""
    print("\n" + "=" * 80)
    print("5. AUDITORÍA DE SINTAXIS EN SCRIPTS DE REPORTES")
    print("=" * 80)

    problemas = []
    archivos_reportes = [
        "generar_reporte_cifras.py",
        "generar_reporte_separado.py",
        "generar_reporte_trazo.py",
    ]

    import os

    for archivo in archivos_reportes:
        ruta = f"c:\\Users\\francisco.castaneda\\almacen-pinfra\\{archivo}"
        if os.path.exists(ruta):
            print(f"\n[*] Analizando {archivo}...")
            try:
                with open(ruta, "r", encoding="utf-8") as f:
                    contenido = f.read()

                    # Verificar importaciones críticas
                    importaciones_requeridas = [
                        "from app import",
                        "create_app",
                        "Producto",
                        "OrdenCompraDetalle",
                        "Requisicion",
                    ]

                    importaciones_encontradas = 0
                    for imp in importaciones_requeridas:
                        if imp in contenido:
                            importaciones_encontradas += 1

                    print(
                        f"    Importaciones: {importaciones_encontradas}/{len(importaciones_requeridas)}"
                    )

                    # Verificar que use los modelos correctamente
                    if "orden_compra_id == 10" in contenido:
                        print(f"    ✅ Usa filtro OC-INICIAL correctamente (ID=10)")

                    if "orden_compra_id != 10" in contenido:
                        print(f"    ✅ Usa filtro OC/FACTURAS correctamente (ID!=10)")

                    # Verificar sintaxis Python
                    try:
                        compile(contenido, archivo, "exec")
                        print(f"    ✅ Sintaxis Python válida")
                    except SyntaxError as e:
                        problemas.append(
                            f"❌ {archivo}: Error de sintaxis en línea {e.lineno}: {e.msg}"
                        )
                        print(f"    ❌ Error de sintaxis: {e}")

            except Exception as e:
                problemas.append(f"❌ {archivo}: No se pudo leer ({e})")
                print(f"    ❌ Error: {e}")
        else:
            problemas.append(f"❌ {archivo}: Archivo no encontrado")
            print(f"    ❌ Archivo no existe")

    return problemas


def generar_resumen():
    """Genera resumen final de auditoría"""
    print("\n" + "=" * 80)
    print("RESUMEN FINAL DE AUDITORÍA")
    print("=" * 80)

    resumen = {
        "timestamp": datetime.now().isoformat(),
        "problemas": [],
        "validaciones": [],
    }

    # Ejecutar todas las auditorías
    problemas_estructura = auditar_estructura_tablas()
    problemas_integridad = auditar_integridad_datos()
    problemas_trazabilidad = auditar_trazabilidad()
    problemas_reportes = auditar_reportes()
    problemas_sintaxis = auditar_sintaxis_reportes()

    # Consolidar problemas
    todos_problemas = (
        problemas_estructura
        + problemas_integridad
        + problemas_trazabilidad
        + problemas_reportes
        + problemas_sintaxis
    )

    print("\n" + "=" * 80)
    print("PROBLEMAS ENCONTRADOS:")
    print("=" * 80)

    if todos_problemas:
        for i, problema in enumerate(todos_problemas, 1):
            print(f"{i}. {problema}")
            resumen["problemas"].append(problema)
    else:
        print("✅ NO SE ENCONTRARON PROBLEMAS")
        resumen["validaciones"].append("Auditoría completada sin errores críticos")

    # Guardar resumen en archivo
    with open("auditoria_exhaustiva_resultado.json", "w", encoding="utf-8") as f:
        json.dump(resumen, f, indent=2, ensure_ascii=False)

    print(f"\n[OK] Resultado guardado en auditoria_exhaustiva_resultado.json")

    return resumen


if __name__ == "__main__":
    with app.app_context():
        resumen = generar_resumen()

        print("\n" + "=" * 80)
        print(f"Total de problemas encontrados: {len(resumen['problemas'])}")
        print("=" * 80)
