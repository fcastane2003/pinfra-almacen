from src.models import db, Usuario
from src.config import config
from flask import Flask
import os

# Crear app para acceder a la BD
app = Flask(__name__)
app.config.from_object(config['development'])
db.init_app(app)

with app.app_context():
    # Buscar usuario admin
    usuario = Usuario.query.filter_by(username='admin').first()
    if usuario:
        print(f'Usuario encontrado: {usuario.username}')
        print(f'Nombre: {usuario.nombre}')
        print(f'Email: {usuario.email}')
        print(f'Activo: {usuario.activo}')
        print(f'Hash de contraseña: {usuario.password_hash}')

        # Verificar contraseña
        es_valida = usuario.verify_password('admin123')
        print(f'Contraseña "admin123" es válida: {es_valida}')

        # Verificar otros posibles passwords
        passwords_a_probar = ['admin', 'admin123', '123456', 'password']
        for pwd in passwords_a_probar:
            if usuario.verify_password(pwd):
                print(f'✅ Contraseña correcta encontrada: {pwd}')
                break
        else:
            print('❌ Ninguna contraseña común funciona')
    else:
        print('❌ Usuario admin no encontrado')