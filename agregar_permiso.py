from app import app, db
from src.models.usuarios import RolPrivilegio

with app.app_context():
    # Rol Almacén es el ID 4
    rol_id = 4

    # Crear el permiso registrar_entrega para requisiciones
    nueva_permiso = RolPrivilegio(
        rol_id=rol_id,
        modulo="requisiciones",
        accion="registrar_entrega",
        permitido=True,
    )

    db.session.add(nueva_permiso)
    db.session.commit()

    print("✓ Permiso 'registrar_entrega' agregado al rol Almacén")

    # Verificar que fue agregado
    verificar = RolPrivilegio.query.filter_by(
        rol_id=rol_id, modulo="requisiciones", accion="registrar_entrega"
    ).first()

    if verificar:
        print(f"✓ Permiso verificado: {verificar.accion} = {verificar.permitido}")
