#!/usr/bin/env python
"""Script para establecer contraseña de admin"""

from app import app, db
from src.models.usuarios import Usuario

app.app_context().push()

# Buscar usuario admin
admin = Usuario.query.filter_by(username="admin").first()

if admin:
    # Establecer contraseña
    admin.set_password("admin123")
    db.session.commit()
    print(f"✅ Contraseña establecida para usuario 'admin'")
    print(f"   Username: admin")
    print(f"   Password: admin123")
else:
    print("❌ Usuario admin no encontrado")
