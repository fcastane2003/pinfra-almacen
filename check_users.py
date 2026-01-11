#!/usr/bin/env python
from src.extensions import db
from src.models import Usuario
from app import app

with app.app_context():
    usuarios = Usuario.query.all()
    print(f"Total usuarios: {len(usuarios)}")
    for u in usuarios[:10]:
        print(f"  - {u.username} ({u.email})")
