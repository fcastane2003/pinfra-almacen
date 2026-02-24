from app import app, db
from src.models.usuarios import Usuario
from werkzeug.security import generate_password_hash

app.app_context().push()

# Ver usuarios actuales
usuarios = Usuario.query.all()
print(f"Usuarios actuales: {len(usuarios)}")
for u in usuarios[:5]:
    print(f"  - {u.username}")

# Crear/actualizar admin
admin = Usuario.query.filter_by(username="admin").first()
if admin:
    print(f"\n✓ Admin existe")
    # Actualizar contraseña
    admin.password_hash = generate_password_hash("admin")
    db.session.commit()
    print(f"✓ Contraseña de admin actualizada")
else:
    print("\n✗ Admin no existe, creando...")
    admin = Usuario(
        username="admin",
        nombre="Administrador",
        email="admin@system.com",
        password_hash=generate_password_hash("admin"),
        activo=True,
    )
    db.session.add(admin)
    db.session.commit()
    print(f"✓ Admin creado")
