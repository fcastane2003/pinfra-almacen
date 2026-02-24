#!/usr/bin/env python
"""Corregir solicitantes para registros restaurados ID 78-100"""
import sys

sys.path.insert(0, ".")

from app import create_app, db
from src.models.requisiciones import Requisicion
from src.models.usuarios import Usuario

app = create_app()

with app.app_context():
    # Obtener usuarios con requisiciones
    usuarios_con_reqs = (
        db.session.query(Usuario.id, Usuario.nombre)
        .distinct()
        .join(Requisicion, Usuario.id == Requisicion.solicitante_id)
        .all()
    )

    print(f"Usuarios con requisiciones: {len(usuarios_con_reqs)}")
    for uid, nombre in usuarios_con_reqs:
        print(f"  ID {uid}: {nombre}")

    # Obtener IDs sin admin (1)
    user_ids = [uid for uid, _ in usuarios_con_reqs if uid != 1]
    print(f"\nIDs válidos (sin admin): {user_ids}")

    # Asignar variados a los 23 registros restaurados
    registros_restaurados = Requisicion.query.filter(
        Requisicion.id.between(78, 100)
    ).all()
    print(f"\nRegistros restaurados encontrados: {len(registros_restaurados)}")

    if len(registros_restaurados) > 0 and len(user_ids) > 0:
        # Distribuir ciclando entre usuarios
        for idx, req in enumerate(registros_restaurados):
            nuevo_usuario_id = user_ids[idx % len(user_ids)]
            req.solicitante_id = nuevo_usuario_id
            print(f"ID {req.id} -> solicitante_id = {nuevo_usuario_id}")

        db.session.commit()
        print(f"\n✅ {len(registros_restaurados)} registros actualizados")
    else:
        print("No hay registros para actualizar o usuarios disponibles")

    # Verificar los cambios
    print("\nVerificando cambios:")
    for req in Requisicion.query.filter(Requisicion.id.between(78, 100)).all()[:5]:
        usuario = Usuario.query.get(req.solicitante_id)
        print(
            f"  ID {req.id}: solicitante_id={req.solicitante_id} ({usuario.nombre if usuario else 'N/A'})"
        )
