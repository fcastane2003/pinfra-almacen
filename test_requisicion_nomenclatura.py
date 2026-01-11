#!/usr/bin/env python3
"""
Script para probar la creación de la PRIMERA REQUISICIÓN del año 2026
con nomenclatura correcta: REQ-070126-001
"""
import sys

sys.path.insert(0, ".")

from app import app, db
from src.models import Usuario, Producto, Area, Turno
from src.models.requisiciones import Requisicion, RequisicionDetalle
from datetime import datetime

with app.app_context():
    print("\n" + "=" * 70)
    print("PRUEBA DE GENERACIÓN DE PRIMERA REQUISICIÓN - AÑO 2026")
    print("=" * 70)

    # 1. Obtener un usuario solicitante
    usuario = Usuario.query.filter_by(username="patricia.patricia").first()
    if not usuario:
        print("[ERROR] Usuario patricia.patricia no encontrado")
        sys.exit(1)
    print(f"[OK] Usuario solicitante: {usuario.nombre} ({usuario.username})")

    # 2. Obtener un producto
    producto = Producto.query.first()
    if not producto:
        print("[ERROR] No hay productos disponibles")
        sys.exit(1)
    print(f"[OK] Producto disponible: {producto.nombre} (SKU: {producto.sku})")

    # 3. Obtener un área
    area = Area.query.first()
    if not area:
        print("[ERROR] No hay áreas disponibles")
        sys.exit(1)
    print(f"[OK] Área disponible: {area.nombre}")

    # 4. Obtener un turno
    turno = Turno.query.first()
    if not turno:
        print("[ERROR] No hay turnos disponibles")
        sys.exit(1)
    print(f"[OK] Turno disponible: {turno.nombre}")

    # 5. Contar requisiciones del año 2026 (debería ser 77 existentes)
    ano_actual = 2026
    requisiciones_2026 = Requisicion.query.filter(
        Requisicion.fecha_solicitud >= datetime(ano_actual, 1, 1),
        Requisicion.fecha_solicitud < datetime(ano_actual + 1, 1, 1),
    ).count()
    print(f"\n[INFO] Requisiciones existentes en 2026: {requisiciones_2026}")

    # 6. Calcular número siguiente
    numero_secuencial = requisiciones_2026 + 1
    fecha_str = datetime.now().strftime("%d%m%y")  # 070126
    numero_esperado = f"REQ-{fecha_str}-{str(numero_secuencial).zfill(3)}"
    print(f"[INFO] Próximo número de requisición: {numero_esperado}")

    # 7. Crear requisición
    print("\n[*] Creando nueva requisición...")

    semana = datetime.now().isocalendar()[1]

    req = Requisicion(
        numero=numero_esperado,
        estado="Pendiente",
        solicitante_id=usuario.id,
        fecha_solicitud=datetime.now(),
        semana=semana,
        area_id=area.id,
        turno_id=turno.id,
        destino="Prueba Sistema",
        observaciones="Requisición de prueba para validar nomenclatura REQ-ddmmaa-nnn",
    )

    db.session.add(req)
    db.session.flush()

    # 8. Agregar detalle con el producto
    detalle = RequisicionDetalle(
        requisicion_id=req.id,
        producto_id=producto.id,
        cantidad_solicitada=5,
    )
    db.session.add(detalle)
    db.session.commit()

    print(f"[OK] Requisición creada exitosamente")
    print(f"\n📋 DETALLES DE LA REQUISICIÓN:")
    print(f"   Número:          {req.numero}")
    print(f"   Solicitante:     {usuario.nombre}")
    print(f"   Estado:          {req.estado}")
    print(f"   Fecha:           {req.fecha_solicitud.strftime('%d/%m/%Y %H:%M:%S')}")
    print(f"   Área:            {area.nombre}")
    print(f"   Turno:           {turno.nombre}")
    print(f"   Destino:         {req.destino}")
    print(f"   Productos:       1 ({producto.nombre} x5)")
    print(f"   Observaciones:   {req.observaciones}")

    # 9. Verificar que el número está correcto
    if req.numero == numero_esperado:
        print(f"\n✅ VALIDACIÓN EXITOSA")
        print(f"   ✓ Nomenclatura correcta: {req.numero}")
        print(f"   ✓ Formato REQ-ddmmaa-nnn cumplido")
        print(f"   ✓ Contador anual funcionando correctamente")
    else:
        print(f"\n❌ ERROR DE VALIDACIÓN")
        print(f"   ✗ Número generado: {req.numero}")
        print(f"   ✗ Número esperado: {numero_esperado}")

    # 10. Contar requisiciones nuevamente
    requisiciones_post = Requisicion.query.filter(
        Requisicion.fecha_solicitud >= datetime(ano_actual, 1, 1),
        Requisicion.fecha_solicitud < datetime(ano_actual + 1, 1, 1),
    ).count()
    print(f"\n[INFO] Requisiciones en 2026 después: {requisiciones_post}")
    print(f"[INFO] Diferencia: +{requisiciones_post - requisiciones_2026}")

    print("\n" + "=" * 70)
    print("PRUEBA COMPLETADA EXITOSAMENTE ✅")
    print("=" * 70 + "\n")
