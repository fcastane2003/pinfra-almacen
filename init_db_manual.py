#!/usr/bin/env python
"""
Script to initialize database
"""
from app import app
from src.extensions import db

with app.app_context():
    print("[*] Creating tables...")
    db.create_all()
    print("[✓] Tables created")

    # Initialize data
    from database.init_data import init_db_data

    print("[*] Initializing data...")
    init_db_data(app)
    print("[✓] Database initialized")
