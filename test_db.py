import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from app import app, db
from src.models.usuarios import Usuario, Rol, RolPrivilegio

with app.app_context():
    try:
        # Verificar tabla roles_privilegios
        total_registros = RolPrivilegio.query.count()
        print(f"\n✅ Total de registros en roles_privilegios: {total_registros}")

        if total_registros == 0:
            print("❌ LA TABLA roles_privilegios ESTÁ VACÍA!")
            print("\nVerificando si existen roles:")
            roles = Rol.query.all()
            print(f"Total de roles: {len(roles)}")
            for rol in roles:
                print(f"  - {rol.nombre} (ID: {rol.id})")
        else:
            # Listar los primeros registros
            registros = RolPrivilegio.query.limit(10).all()
            print("\nPrimeros 10 registros:")
            for r in registros:
                print(
                    f"  rol_id={r.rol_id}, modulo={r.modulo}, accion={r.accion}, permitido={r.permitido}"
                )

            print(
                "\n✅ BD tiene datos de permisos. El problema está en el Frontend o API."
            )

    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
