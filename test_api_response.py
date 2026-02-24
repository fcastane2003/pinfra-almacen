import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from app import app, db
from src.models.usuarios import Usuario, Rol, RolPrivilegio
import json

with app.app_context():
    # Simular el endpoint
    usuario = Usuario.query.get(2)  # Cesar Carpio

    if usuario:
        print(f"Usuario: {usuario.nombre} (ID: {usuario.id})")
        print(f"Rol ID: {usuario.rol_id}")

        # Obtener permisos de BD
        permisos_bd = RolPrivilegio.query.filter_by(rol_id=usuario.rol_id).all()

        print(f"\nPermisos en BD para rol_id={usuario.rol_id}:")
        for p in permisos_bd:
            print(f"  {p.modulo:15} | {p.accion:20} | permitido={p.permitido}")

        print(f"\nTotal: {len(permisos_bd)} registros")
    else:
        print("Usuario no encontrado")
