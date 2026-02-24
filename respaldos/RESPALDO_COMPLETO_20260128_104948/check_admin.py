from app import app
from src.models.usuarios import Usuario

ctx = app.app_context()
ctx.push()

admin = Usuario.query.filter_by(username="admin").first()
if admin:
    print(f"✅ Admin encontrado: {admin.username}")
    print(f"Email: {admin.email}")
else:
    print("❌ Admin no encontrado")
    print("\nUsuarios en BD:")
    users = Usuario.query.all()
    for u in users[:5]:
        print(f"  - {u.username} ({u.email})")
