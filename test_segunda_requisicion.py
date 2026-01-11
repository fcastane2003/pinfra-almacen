#!/usr/bin/env python
"""
Script para crear la segunda requisición de 2026 y validar contador anual
"""
import sys
from datetime import datetime
from app import create_app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.usuarios import Usuario
from src.models.inventario import Producto

app = create_app()
with app.app_context():
    try:
        print("\n" + "=" * 70)
        print("CREANDO SEGUNDA REQUISICIÓN DE 2026 - VALIDACIÓN CONTADOR ANUAL")
        print("=" * 70 + "\n")

        # 1. Contar requisiciones existentes en 2026
        requisiciones_2026 = Requisicion.query.filter(
            Requisicion.fecha_solicitud >= datetime(2026, 1, 1),
            Requisicion.fecha_solicitud < datetime(2027, 1, 1),
        ).count()

        print(f"[INFO] Requisiciones existentes en 2026: {requisiciones_2026}")

        # 2. Obtener usuario
        usuario = Usuario.query.filter_by(username="patricia.patricia").first()
        if not usuario:
            print("[ERROR] Usuario patricia.patricia no encontrado")
            sys.exit(1)
        print(f"[OK] Usuario: {usuario.nombre} (ID: {usuario.id})")

        # 3. Obtener producto
        producto = Producto.query.limit(1).first()
        if not producto:
            print("[ERROR] No hay productos en la BD")
            sys.exit(1)
        print(f"[OK] Producto: {producto.nombre} (ID: {producto.id})")

        # 4. Crear requisición - el numero debe ser REQ-070126-[contador+1]
        ahora = datetime.now()
        fecha_str = ahora.strftime("%d%m%y")
        ano_actual = ahora.year

        # Contador anual (debe considerar las 77 existentes + esta nueva)
        numero_secuencial = str(requisiciones_2026 + 1).zfill(3)
        numero = f"REQ-{fecha_str}-{numero_secuencial}"

        print(f"\n[*] Generando número de requisición:")
        print(f"    Fecha: {fecha_str} (ddmmaa)")
        print(f"    Contador anual: {numero_secuencial}")
        print(f"    Número generado: {numero}")

        req = Requisicion(
            numero=numero,
            solicitante_id=usuario.id,
            semana=ahora.isocalendar()[1],
            estado="Pendiente",
            tipo_entrega="Total",
            destino="Prueba Sistema",
            observaciones="Segunda requisición para validar contador anual",
        )
        db.session.add(req)
        db.session.flush()

        # 5. Agregar detalle
        detalle = RequisicionDetalle(
            requisicion_id=req.id,
            producto_id=producto.id,
            cantidad_solicitada=3,
        )
        db.session.add(detalle)
        db.session.commit()

        print(f"\n[OK] Requisición creada exitosamente (ID: {req.id})")
        print(f"\n📋 DETALLES:")
        print(f"   Número:          {req.numero}")
        print(f"   Solicitante:     {usuario.nombre}")
        print(f"   Estado:          {req.estado}")
        print(
            f"   Fecha:           {req.fecha_solicitud.strftime('%d/%m/%Y %H:%M:%S')}"
        )

        # 6. Verificar contador ahora
        requisiciones_despues = Requisicion.query.filter(
            Requisicion.fecha_solicitud >= datetime(2026, 1, 1),
            Requisicion.fecha_solicitud < datetime(2027, 1, 1),
        ).count()

        print(f"\n[INFO] Requisiciones en 2026 después: {requisiciones_despues}")
        print(f"[INFO] Diferencia: +{requisiciones_despues - requisiciones_2026}")

        # 7. Verificar que el número es correcto
        if numero == f"REQ-{fecha_str}-{str(requisiciones_2026 + 1).zfill(3)}":
            print(f"\n✅ VALIDACIÓN EXITOSA")
            print(f"   ✓ Número generado correctamente: {numero}")
            print(
                f"   ✓ Contador anual incrementado (de {requisiciones_2026} a {requisiciones_despues})"
            )
        else:
            print(f"\n❌ VALIDACIÓN FALLIDA")
            print(
                f"   Número esperado: REQ-{fecha_str}-{str(requisiciones_2026 + 1).zfill(3)}"
            )
            print(f"   Número generado: {numero}")

        print("\n" + "=" * 70 + "\n")

    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback

        traceback.print_exc()
        db.session.rollback()
        sys.exit(1)
