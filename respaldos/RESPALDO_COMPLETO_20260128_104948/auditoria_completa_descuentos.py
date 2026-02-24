#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORA EXHAUSTIVA DE REQUISICIONES Y DESCUENTOS DE INVENTARIO
Verifica si los productos de requisiciones entregadas se descontaron correctamente
"""

import sys
from datetime import datetime
from app import app, db
from src.models.requisiciones import (
    Requisicion,
    RequisicionDetalle,
    RequisicionDetalleLote,
)
from src.models.inventario import MovimientoInventario, Lote, Producto
from src.models.usuarios import Usuario


def get_estado_display(estado):
    """Retorna el estado formateado"""
    estados = {
        "Borrador": "[BORRADOR]",
        "Pendiente": "[PENDIENTE]",
        "Validada": "[VALIDADA]",
        "Aprobada": "[APROBADA]",
        "Entregada": "[ENTREGADA]",
        "Completada": "[COMPLETADA]",
        "Rechazada": "[RECHAZADA]",
    }
    return f"{estados.get(estado, '?')} {estado}" if estado else "[SIN ESTADO]"


def auditoria_requisiciones():
    """Realiza auditora completa de requisiciones"""

    with app.app_context():
        print("\n" + "=" * 100)
        print("AUDITORIA EXHAUSTIVA DE REQUISICIONES Y DESCUENTOS DE INVENTARIO")
        print("=" * 100)
        print(f"Fecha de auditoria: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # 1. ESTADSTICAS GENERALES
        print("\n[ESTADISTICAS GENERALES]")
        print("-" * 100)

        total_reqs = Requisicion.query.count()
        reqs_entregadas = Requisicion.query.filter_by(estado="Entregada").count()
        reqs_pendientes = Requisicion.query.filter_by(estado="Pendiente").count()
        reqs_sin_estado = Requisicion.query.filter(Requisicion.estado == None).count()

        print(f"Total de requisiciones: {total_reqs}")
        print(f"   Entregadas: {reqs_entregadas}")
        print(f"   Pendientes: {reqs_pendientes}")
        print(f"   Sin estado: {reqs_sin_estado}")
        print(
            f"   Otros estados: {total_reqs - reqs_entregadas - reqs_pendientes - reqs_sin_estado}"
        )

        # 2. AUDITORA DETALLADA POR REQUISICIN ENTREGADA
        print("\n\n AUDITORA DETALLADA DE REQUISICIONES ENTREGADAS")
        print("-" * 100)

        reqs_entregadas_list = (
            Requisicion.query.filter_by(estado="Entregada")
            .order_by(Requisicion.fecha_entrega.desc())
            .all()
        )

        discrepancias = []
        descuentos_ok = 0
        descuentos_fallidos = 0

        for idx, req in enumerate(reqs_entregadas_list, 1):
            print(f"\n[{idx}/{len(reqs_entregadas_list)}] Requisicin: {req.numero}")
            print(f"    ID: {req.id} | Estado: {get_estado_display(req.estado)}")
            print(
                f"    Solicitante: {req.solicitante.nombre if req.solicitante else 'N/A'}"
            )
            print(
                f"    Fecha solicitud: {req.fecha_solicitud.strftime('%Y-%m-%d') if req.fecha_solicitud else 'N/A'}"
            )
            print(
                f"    Fecha entrega: {req.fecha_entrega.strftime('%Y-%m-%d') if req.fecha_entrega else 'N/A'}"
            )

            # Detalles de la requisicin
            detalles = RequisicionDetalle.query.filter_by(requisicion_id=req.id).all()
            print(f"\n    Detalles ({len(detalles)} lneas):")

            if not detalles:
                print("      SIN DETALLES")
                continue

            for det_idx, detalle in enumerate(detalles, 1):
                producto = Producto.query.get(detalle.producto_id)
                print(
                    f"\n      [{det_idx}] Producto: {producto.nombre if producto else f'ID {detalle.producto_id}'}"
                )
                print(f"          SKU: {producto.sku if producto else 'N/A'}")
                print(f"          Cantidad solicitada: {detalle.cantidad_solicitada}")
                print(f"          Cantidad entregada: {detalle.cantidad_entregada}")

                # Verificar movimientos de inventario
                movimientos = MovimientoInventario.query.filter(
                    MovimientoInventario.referencia_id == req.id,
                    MovimientoInventario.referencia_tipo == "requisicion",
                    MovimientoInventario.producto_id == detalle.producto_id,
                ).all()

                cantidad_descontada = sum(
                    m.cantidad for m in movimientos if m.tipo == "SALIDA"
                )
                cantidad_esperada = (
                    detalle.cantidad_entregada
                    if detalle.cantidad_entregada
                    else detalle.cantidad_solicitada
                )

                print(f"          Cantidad descontada: {cantidad_descontada}")

                if cantidad_descontada == cantidad_esperada:
                    print(f"          DESCUENTO CORRECTO")
                    descuentos_ok += 1
                elif cantidad_descontada == 0:
                    print(f"           SIN DESCUENTO - Se esperaba {cantidad_esperada}")
                    discrepancias.append(
                        {
                            "requisicion": req.numero,
                            "req_id": req.id,
                            "producto": (
                                producto.nombre
                                if producto
                                else f"ID {detalle.producto_id}"
                            ),
                            "problema": "Sin descuento",
                            "esperado": cantidad_esperada,
                            "actual": cantidad_descontada,
                        }
                    )
                    descuentos_fallidos += 1
                else:
                    print(
                        f"            DESCUENTO PARCIAL - Se esperaba {cantidad_esperada}, se descont {cantidad_descontada}"
                    )
                    discrepancias.append(
                        {
                            "requisicion": req.numero,
                            "req_id": req.id,
                            "producto": (
                                producto.nombre
                                if producto
                                else f"ID {detalle.producto_id}"
                            ),
                            "problema": "Descuento parcial",
                            "esperado": cantidad_esperada,
                            "actual": cantidad_descontada,
                        }
                    )
                    descuentos_fallidos += 1

                # Mostrar detalles de lotes si existen
                lotes = RequisicionDetalleLote.query.filter_by(
                    requisicion_detalle_id=detalle.id
                ).all()

                if lotes:
                    print(f"          Lotes consumidos ({len(lotes)}):")
                    for lote_det in lotes:
                        lote = Lote.query.get(lote_det.lote_id)
                        print(
                            f"             Lote: {lote.numero if lote else f'ID {lote_det.lote_id}'}"
                        )
                        print(f"              Cantidad: {lote_det.cantidad_consumida}")
                        if lote:
                            print(
                                f"              Vencimiento: {lote.fecha_vencimiento.strftime('%Y-%m-%d') if lote.fecha_vencimiento else 'N/A'}"
                            )

        # 3. RESUMEN DE DISCREPANCIAS
        print("\n\n" + "=" * 100)
        print(" RESUMEN DE RESULTADOS")
        print("=" * 100)

        print(
            f"\nTotal de lneas de requisicin entregada: {sum(len(RequisicionDetalle.query.filter_by(requisicion_id=r.id).all()) for r in reqs_entregadas_list)}"
        )
        print(f"   Descuentos correctos: {descuentos_ok}")
        print(f"   Descuentos fallidos/parciales: {descuentos_fallidos}")

        if descuentos_ok + descuentos_fallidos > 0:
            porcentaje = (descuentos_ok / (descuentos_ok + descuentos_fallidos)) * 100
            print(f"   Tasa de xito: {porcentaje:.1f}%")

        # 4. LISTADO DE DISCREPANCIAS
        if discrepancias:
            print(f"\n\n  DISCREPANCIAS ENCONTRADAS ({len(discrepancias)})")
            print("-" * 100)
            print(
                f"{'Requisicin':<20} {'Producto':<40} {'Problema':<25} {'Esperado':<10} {'Actual':<10}"
            )
            print("-" * 100)

            for disc in discrepancias:
                print(
                    f"{disc['requisicion']:<20} {disc['producto'][:39]:<40} {disc['problema']:<25} {disc['esperado']:<10} {disc['actual']:<10}"
                )
        else:
            print(
                "\n NO SE ENCONTRARON DISCREPANCIAS - Todos los descuentos son correctos"
            )

        # 5. ANLISIS DE REQUISICIONES PENDIENTES
        print(f"\n\n ANLISIS DE REQUISICIONES PENDIENTES")
        print("-" * 100)

        reqs_pendientes_list = (
            Requisicion.query.filter_by(estado="Pendiente")
            .order_by(Requisicion.fecha_solicitud)
            .limit(10)
            .all()
        )

        print(
            f"Total pendientes: {Requisicion.query.filter_by(estado='Pendiente').count()}"
        )
        print(f"Mostrando primeras 10:\n")

        for idx, req in enumerate(reqs_pendientes_list, 1):
            detalles = RequisicionDetalle.query.filter_by(requisicion_id=req.id).all()
            print(
                f"[{idx}] {req.numero} - {req.solicitante.nombre if req.solicitante else 'N/A'} ({len(detalles)} lneas)"
            )

        # 6. ANLISIS DE MOVIMIENTOS DE INVENTARIO
        print(f"\n\n ANLISIS DE MOVIMIENTOS DE INVENTARIO")
        print("-" * 100)

        movimientos_total = MovimientoInventario.query.count()
        movimientos_salida = MovimientoInventario.query.filter_by(tipo="SALIDA").count()
        movimientos_req = MovimientoInventario.query.filter(
            MovimientoInventario.referencia_id != None
        ).count()

        print(f"Total movimientos: {movimientos_total}")
        print(f"   Salidas (descuentos): {movimientos_salida}")
        print(f"   Por requisiciones: {movimientos_req}")

        # 7. VERIFICACIN DE INTEGRIDAD
        print(f"\n\n VERIFICACIN DE INTEGRIDAD")
        print("-" * 100)

        # Requisiciones sin detalles
        reqs_sin_detalles = []
        for req in Requisicion.query.filter_by(estado="Entregada").all():
            if not RequisicionDetalle.query.filter_by(requisicion_id=req.id).first():
                reqs_sin_detalles.append(req)

        if reqs_sin_detalles:
            print(f"  {len(reqs_sin_detalles)} requisiciones entregadas sin detalles:")
            for req in reqs_sin_detalles:
                print(f"     {req.numero}")
        else:
            print(" Todas las requisiciones entregadas tienen detalles")

        # Requisiciones sin usuario
        reqs_sin_usuario = Requisicion.query.filter(
            Requisicion.solicitante_id == None
        ).count()

        if reqs_sin_usuario > 0:
            print(f"  {reqs_sin_usuario} requisiciones sin solicitante asignado")
        else:
            print(" Todas las requisiciones tienen solicitante")

        print("\n" + "=" * 100)
        print(" AUDITORA COMPLETADA")
        print("=" * 100 + "\n")

        # Guardar reporte
        generar_reporte_archivo(
            discrepancias, descuentos_ok, descuentos_fallidos, reqs_entregadas_list
        )


def generar_reporte_archivo(discrepancias, ok, fallidos, reqs):
    """Genera reporte en archivo"""

    filename = "AUDITORIA_DESCUENTOS_REQUISICIONES.txt"

    with open(filename, "w", encoding="utf-8") as f:
        f.write("=" * 100 + "\n")
        f.write("AUDITORA EXHAUSTIVA DE REQUISICIONES Y DESCUENTOS DE INVENTARIO\n")
        f.write("=" * 100 + "\n\n")
        f.write(
            f"Fecha de auditora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        )

        f.write(f"RESUMEN:\n")
        f.write(f"  Total requisiciones entregadas: {len(reqs)}\n")
        f.write(f"  Descuentos correctos: {ok}\n")
        f.write(f"  Descuentos fallidos/parciales: {fallidos}\n")

        if ok + fallidos > 0:
            porcentaje = (ok / (ok + fallidos)) * 100
            f.write(f"  Tasa de xito: {porcentaje:.1f}%\n\n")

        if discrepancias:
            f.write(f"\nDISCREPANCIAS ENCONTRADAS ({len(discrepancias)}):\n")
            f.write("-" * 100 + "\n")
            for disc in discrepancias:
                f.write(f"Requisicin: {disc['requisicion']} (ID: {disc['req_id']})\n")
                f.write(f"  Producto: {disc['producto']}\n")
                f.write(f"  Problema: {disc['problema']}\n")
                f.write(f"  Cantidad esperada: {disc['esperado']}\n")
                f.write(f"  Cantidad actual: {disc['actual']}\n\n")
        else:
            f.write("\n NO SE ENCONTRARON DISCREPANCIAS\n")

        f.write("\n" + "=" * 100 + "\n")

    print(f"\n Reporte guardado en: {filename}")


if __name__ == "__main__":
    auditoria_requisiciones()
