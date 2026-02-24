from app import app, db
from src.models.usuarios import Usuario

app.app_context().push()

# Verificar usuarios
usuarios = Usuario.query.all()
print(f"Total usuarios: {len(usuarios)}")

for u in usuarios:
    print(f"  - {u.nombre_usuario} (activo: {u.activo})")

# Ver si existe admin
admin = Usuario.query.filter_by(nombre_usuario="admin").first()
if admin:
    print(f"\n✓ Admin existe: {admin.nombre_usuario}")
    print(f"  Contraseña hash: {admin.password_hash[:20]}...")

    # Probar verificación
    from werkzeug.security import check_password_hash

    resultado = check_password_hash(admin.password_hash, "admin")
    print(f"  ¿Contraseña 'admin' es válida? {resultado}")
else:
    print("\n✗ Admin NO existe")
