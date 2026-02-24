import sys

sys.path.insert(0, "c:\\Users\\francisco.castaneda\\almacen-pinfra")

from app import app, db
from src.models.usuarios import Usuario, Rol, RolPrivilegio

print("Iniciando diagnóstico...")

with app.app_context():
    try:
        # Verificar tabla roles_privilegios
        total_registros = RolPrivilegio.query.count()
        print(f"Total de registros en roles_privilegios: {total_registros}")

        if total_registros == 0:
            print("LA TABLA ESTA VACIA - SIN DATOS DE PERMISOS")
        else:
            print("LA TABLA TIENE DATOS")

    except Exception as e:
        print(f"Error: {e}")
        import traceback

        traceback.print_exc()
