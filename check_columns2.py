#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

sys.path.insert(0, ".")
from app import app

with app.app_context():
    from sqlalchemy import inspect
    from app import db

    inspector = inspect(db.engine)
    cols = inspector.get_columns("ordenes_compra_detalle")
    print("\nColumnas de ordenes_compra_detalle:")
    for col in cols:
        print(f'  - {col["name"]}')
