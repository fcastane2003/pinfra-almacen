from app import create_app, db
from src.models.usuarios import Usuario, Rol

app = create_app()
ctx = app.app_context()
ctx.push()

admin = Usuario.query.filter_by(username="admin").first()

if admin:
    print("[*] Usuario admin encontrado")
    print("    Nombre: {}".format(admin.nombre))
    print("    Rol ID: {}".format(admin.rol_id))
    print("    Rol obj: {}".format(admin.rol_obj.nombre if admin.rol_obj else "None"))

    # Obtener o crear rol Administrador
    admin_rol = Rol.query.filter_by(codigo="administrador").first()
    if not admin_rol:
        print("[*] Creando rol Administrador...")
        admin_rol = Rol(
            codigo="administrador",
            nombre="Administrador",
            descripcion="Rol de Administrador con acceso total",
            nivel_jerarquia=1,
            activo=True,
        )
        db.session.add(admin_rol)
        db.session.commit()

    # Asignar el rol al usuario admin
    if admin.rol_id != admin_rol.id:
        print("[*] Asignando rol Administrador al usuario admin...")
        admin.rol_id = admin_rol.id
        db.session.commit()
        print("[OK] Rol actualizado")
    else:
        print("[OK] Ya tiene el rol correcto")
else:
    print("[ERROR] Usuario admin no encontrado")
