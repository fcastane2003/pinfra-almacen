from flask import Flask
from src.models import db
from src.models.usuarios import Usuario
from src.config.config import config

app = Flask(__name__)
app.config.from_object(config["development"])
db.init_app(app)

with app.app_context():
    usuario = Usuario.query.filter_by(username="admin").first()
    if usuario:
        print("Usuario encontrado:", usuario.username, usuario.email, usuario.activo)
        print("check_password admin123:", usuario.check_password("admin123"))
    else:
        print("Usuario admin no existe")
