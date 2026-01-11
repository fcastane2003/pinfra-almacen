#!/usr/bin/env python3
"""
VERIFICACIÓN CRÍTICA DE BASE DE DATOS
Determinar si los lotes fueron REALMENTE eliminados o solo hay problema de visualización
"""

from app import app, db
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.models.compras import OrdenCompra
from sqlalchemy import func

with app.app_context():
    print("\n" + "=" * 80)
    print("VERIFICACIÓN CRÍTICA DE BASE DE DATOS")
    print("=" * 80)

    # Verificar PROD-065 específicamente
    print("\n[1] DATOS DE PROD-065:")
    prod_65 = Producto.query.get(65)
    if prod_65:
        print(f"  ID: {prod_65.id}")
        print(f"  SKU: {prod_65.sku}")
        print(f"  Stock Actual: {prod_65.stock_actual}")
        print(f"  Descripción: {prod_65.descripcion}")
    else:
        print("  [ERROR] PROD-065 NO ENCONTRADO")

    # Contar lotes para PROD-065
    print("\n[2] LOTES FIFO PARA PROD-065:")
    lotes_65 = TrazabilidadLotesFifo.query.filter_by(producto_id=65).all()
    print(f"  Total lotes encontrados: {len(lotes_65)}")

    if len(lotes_65) == 0:
        print("  [CRÍTICO] SIN LOTES FIFO - DATOS PERDIDOS")
    else:
        for i, lote in enumerate(lotes_65, 1):
            oc = OrdenCompra.query.get(lote.orden_compra_id)
            oc_numero = oc.numero if oc else "UNKNOWN"
            print(f"\n  Lote {i}:")
            print(f"    ID Lote: {lote.id}")
            print(f"    Número: {lote.numero_lote}")
            print(f"    OC: {oc_numero} (ID: {lote.orden_compra_id})")
            print(f"    Cant. Inicial: {lote.cantidad_inicial}")
            print(f"    Cant. Disponible: {lote.cantidad_disponible}")
            print(f"    Cant. Distribuida: {lote.cantidad_distribuida}")
            print(f"    Fecha Entrada: {lote.fecha_entrada}")

    # Estadísticas generales
    print("\n[3] ESTADÍSTICAS GLOBALES:")

    # Stock total en productos
    stock_total = db.session.query(func.sum(Producto.stock_actual)).scalar() or 0
    print(f"  Stock total en tabla productos: {stock_total}")

    # Stock total en FIFO disponible
    fifo_total = (
        db.session.query(func.sum(TrazabilidadLotesFifo.cantidad_disponible)).scalar()
        or 0
    )
    print(f"  Stock total disponible en FIFO: {fifo_total}")

    # Diferencia
    diferencia = stock_total - fifo_total
    print(f"  Diferencia: {diferencia}")

    if diferencia == 0:
        print("  [OK] Sistema EQUILIBRADO")
    else:
        print(f"  [ALERTA] Sistema DESBALANCEADO por {abs(diferencia)} unidades")

    # Contar OCs
    print("\n[4] ÓRDENES DE COMPRA EN LA BD:")
    ocs = OrdenCompra.query.all()
    print(f"  Total OCs: {len(ocs)}")
    ocs_nums = [oc.numero for oc in ocs]
    print(f"  OCs: {', '.join(sorted(ocs_nums)[:20])}")  # Mostrar primeras 20

    # Verificar lotes OC-INICIAL específicamente
    print("\n[5] LOTES CON 'OC-INICIAL' EN NOMBRE:")
    oc_inicial = OrdenCompra.query.filter_by(numero="OC-INICIAL").first()
    if oc_inicial:
        print(f"  OC-INICIAL ID: {oc_inicial.id}")
        lotes_oc_inicial = TrazabilidadLotesFifo.query.filter_by(
            orden_compra_id=oc_inicial.id
        ).all()
        print(f"  Total lotes OC-INICIAL: {len(lotes_oc_inicial)}")

        if len(lotes_oc_inicial) > 0:
            print("\n  Primeros 5 lotes OC-INICIAL:")
            for i, lote in enumerate(lotes_oc_inicial[:5], 1):
                print(
                    f"    {i}. {lote.numero_lote} | PROD-{lote.producto_id} | Cant: {lote.cantidad_inicial}"
                )
    else:
        print("  [INFO] No existe orden OC-INICIAL en BD")

    # Buscar lotes específicos que deberían estar
    print("\n[6] BÚSQUEDA DE LOTES CRÍTICOS PARA PROD-65:")
    lotes_buscados = ["OC-859", "OC-890", "OC-908", "OC-927"]
    for lote_num in lotes_buscados:
        lote = TrazabilidadLotesFifo.query.filter_by(numero_lote=lote_num).first()
        if lote:
            print(f"  ✓ {lote_num} encontrado | PROD-{lote.producto_id}")
        else:
            print(f"  ✗ {lote_num} NO ENCONTRADO - PERDIDO")

    print("\n" + "=" * 80)
