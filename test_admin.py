from src.models import Usuario, db
from app import app

with app.app_context():
    admin = Usuario.query.filter_by(username="admin").first()
    if admin:
        print(f"Usuario admin encontrado:")
        print(f"  ID: {admin.id}")
        print(f"  Username: {admin.username}")
        print(f"  Password Hash: {admin.password_hash[:30]}...")

        # Probar con contraseña conocida
        password_test = "admin123"
        result = admin.verify_password(password_test)
        print(f'  verify_password("admin123"): {result}')

        # Si no funciona, resetear la contraseña
        if not result:
            print('\n⚠️ La contraseña "admin123" no funciona. Reseteando...')
            admin.set_password("admin123")
            db.session.commit()
            print('✅ Contraseña reseteada a "admin123"')

            # Verificar de nuevo
            result2 = admin.verify_password("admin123")
            print(f'  verify_password("admin123") después de reset: {result2}')
    else:
        print("Usuario admin NO encontrado")
