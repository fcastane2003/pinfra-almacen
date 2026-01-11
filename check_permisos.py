from app import app, db
from src.models.usuarios import Usuario, Rol, RolPrivilegio

with app.app_context():
    usuario = Usuario.query.filter_by(username="francisco.castaneda").first()
    if usuario:
        print(f"✓ Usuario: {usuario.nombre} ({usuario.username})")
        print(f"✓ ID Usuario: {usuario.id}")
        print(f"✓ Rol ID: {usuario.rol_id}")

        rol = Rol.query.get(usuario.rol_id)
        if rol:
            print(f"✓ Rol: {rol.nombre}")

        # Ver permisos del rol
        privilegios = RolPrivilegio.query.filter_by(rol_id=usuario.rol_id).all()
        print(f"\n✓ Total permisos del rol: {len(privilegios)}")

        # Buscar permiso específico para registrar_entrega
        registrar_entrega = RolPrivilegio.query.filter_by(
            rol_id=usuario.rol_id, modulo="requisiciones", accion="registrar_entrega"
        ).first()

        if registrar_entrega:
            print(f"✓ Permiso registrar_entrega: {registrar_entrega.permitido}")
        else:
            print(f"✗ Permiso registrar_entrega: NO EXISTE")

        # Listar todos los permisos de requisiciones
        print(f"\n--- Permisos de REQUISICIONES ---")
        req_perms = RolPrivilegio.query.filter_by(
            rol_id=usuario.rol_id, modulo="requisiciones"
        ).all()
        if req_perms:
            for perm in req_perms:
                print(f"  - {perm.accion}: {perm.permitido}")
        else:
            print("  (No hay permisos configurados)")
    else:
        print("✗ Usuario francisco.castaneda no encontrado")
