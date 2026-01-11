from app import create_app, db
from src.models.inventario import Producto
from src.models.usuarios import Usuario

app = create_app()
ctx = app.app_context()
ctx.push()

count = Producto.query.count()
print("[OK] BD OK - {} productos".format(count))

if count == 0:
    print("[WARNING] BD vacia, ejecutar init.py")
    exit(1)

admin = Usuario.query.filter_by(username="admin").first()
if not admin:
    admin = Usuario(
        codigo="ADM001",
        nombre="Administrador",
        username="admin",
        email="admin@pinfra.com",
        activo=True,
    )
    admin.set_password("admin123")
    db.session.add(admin)
    db.session.commit()
    print("[OK] Usuario admin creado")
else:
    print("[OK] Usuario admin OK")

print("[OK] SISTEMA LISTO")
