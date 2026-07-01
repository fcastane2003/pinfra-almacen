"""
Script para asignar privilegio de lectura de requisiciones a todos los roles
"""
from app import create_app
from src.models import db
from src.models.usuarios import Rol, RolPrivilegio

app = create_app()
with app.app_context():
    print('  • Asignando privilegio de lectura de requisiciones a todos los roles...')
    for rol in Rol.query.all():
        existe = RolPrivilegio.query.filter_by(rol_id=rol.id, modulo='requisiciones', accion='leer').first()
        if not existe:
            priv = RolPrivilegio(rol_id=rol.id, modulo='requisiciones', accion='leer', permitido=True)
            db.session.add(priv)
    db.session.commit()
    print('    ✓ Privilegios de lectura de requisiciones asignados a todos los roles')
