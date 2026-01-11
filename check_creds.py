#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import app
from src.models.usuarios import Usuario

with app.app_context():
    users = Usuario.query.all()
    print("Usuarios:")
    for u in users:
        print(f"  - {u.username}")

    user = Usuario.query.filter_by(username="francisco.castaneda").first()
    if user:
        print(f"\nTesting passwords for {user.username}...")
        for pwd in ["francisco123456", "123456", "password", "admin"]:
            if user.verify_password(pwd):
                print(f"[OK] Password: {pwd}")
                break
