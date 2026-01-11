"""
Script para validar usuarios y cambiar contraseña del admin
"""

from app import create_app
from src.models import db
from src.models.usuarios import Usuario
import bcrypt
from datetime import datetime

# Crear aplicación
app = create_app()

# Datos de usuarios del attachment
USUARIOS_DATOS = [
    ("admin", "PakIPf4 @ T1Hz"),
    ("cesar.carpio", "CCarpio123"),
    ("francisco.castaneda", "FCastaneda123"),
    ("belem.garibay", "BGaribay123"),
    ("abel.rivera", "ARivera123"),
    ("lorenzo.cabrera", "LCabrera123"),
    ("arcelia.castaneda", "ACastaneda123"),
    ("armando.hernandez", "AHernandez123"),
    ("cristina.sanchez", "CSanchez123"),
    ("patricia.patricia", "PPatricia123"),
    ("rodrigo.salazar", "RSalazar123"),
    ("rosa.isela", "RIsela123"),
    ("sara.martinez", "SMartinez123"),
    ("sebastian.perez", "SPerez123"),
    ("oralia.martinez", "OMartinez123"),
]


def hash_password(password):
    """Hash una contraseña con bcrypt"""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password, password_hash):
    """Verifica una contraseña contra su hash"""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except:
        return False


def main():
    with app.app_context():
        print("=" * 80)
        print("VALIDACIÓN DE USUARIOS Y ACTUALIZACIÓN DE CONTRASEÑAS")
        print("=" * 80)

        # 1. Verificar que admin existe
        print("\n[1] Buscando usuario admin...")
        admin = Usuario.query.filter_by(username="admin").first()

        if not admin:
            print("❌ Admin no existe. Creando usuario admin...")
            # Crear admin con nueva contraseña
            nueva_pass = "Admin123!"
            admin = Usuario(
                codigo="ADMIN",
                nombre="Administrador del Sistema",
                username="admin",
                password_hash=hash_password(nueva_pass),
                email="admin@almacen-pinfra.com",
                activo=True,
            )
            db.session.add(admin)
            db.session.commit()
            print(f"✅ Admin creado. Contraseña: {nueva_pass}")
        else:
            print(f"✅ Admin existe: {admin.nombre}")
            print(f"   Email: {admin.email}")
            print(f"   Activo: {admin.activo}")

            # Cambiar contraseña del admin
            print("\n[2] Cambiando contraseña del admin...")
            nueva_pass_admin = "Admin123!"
            admin.password_hash = hash_password(nueva_pass_admin)
            admin.activo = True
            db.session.commit()
            print(f"✅ Contraseña del admin actualizada a: {nueva_pass_admin}")

        # 2. Validar/crear otros usuarios
        print("\n[3] Validando otros usuarios...")
        usuarios_creados = 0
        usuarios_existentes = 0

        for username, password in USUARIOS_DATOS[1:]:  # Saltar admin
            usuario = Usuario.query.filter_by(username=username).first()

            if usuario:
                usuarios_existentes += 1
                # Actualizar contraseña
                usuario.password_hash = hash_password(password)
                usuario.activo = True
                db.session.commit()
                print(f"   ✅ {username:25} - Actualizado")
            else:
                usuarios_creados += 1
                # Crear usuario
                nombre_partes = username.split(".")
                nombre = (
                    f"{nombre_partes[0].capitalize()} {nombre_partes[1].capitalize()}"
                )

                nuevo_usuario = Usuario(
                    codigo=username.upper()[:10],
                    nombre=nombre,
                    username=username,
                    password_hash=hash_password(password),
                    email=f"{username}@almacen-pinfra.com",
                    activo=True,
                )
                db.session.add(nuevo_usuario)
                db.session.commit()
                print(f"   ✨ {username:25} - Creado")

        print(
            f"\n   Resumen: {usuarios_existentes} existentes, {usuarios_creados} creados"
        )

        # 3. Listar todos los usuarios
        print("\n[4] Lista completa de usuarios en el sistema:")
        print("-" * 80)
        print(f"{'Username':<30} {'Nombre':<35} {'Email':<25} {'Activo':<8}")
        print("-" * 80)

        todos_usuarios = Usuario.query.order_by(Usuario.username).all()
        for u in todos_usuarios:
            print(
                f"{u.username:<30} {u.nombre:<35} {u.email or 'N/A':<25} {'✅' if u.activo else '❌':<8}"
            )

        # 4. Pruebas de login
        print("\n[5] Probando login para algunos usuarios...")
        print("-" * 80)

        usuarios_prueba = [
            ("admin", "Admin123!"),
            ("cesar.carpio", "CCarpio123"),
            ("francisco.castaneda", "FCastaneda123"),
        ]

        for username, password in usuarios_prueba:
            usuario = Usuario.query.filter_by(username=username).first()

            if usuario and verify_password(password, usuario.password_hash):
                print(f"✅ {username:25} - Login EXITOSO")
            else:
                print(f"❌ {username:25} - Login FALLIDO")

        print("\n" + "=" * 80)
        print("VALIDACIÓN COMPLETADA")
        print("=" * 80)
        print("\nCredenciales de prueba:")
        print("  admin           → Admin123!")
        print("  cesar.carpio    → CCarpio123")
        print("  francisco.castaneda → FCastaneda123")


if __name__ == "__main__":
    main()
