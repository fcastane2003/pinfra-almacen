#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
from pathlib import Path
from app import app, db

print("\n[INICIALIZADOR DE BD]")
print("-" * 80)

with app.app_context():
    # Crear tablas
    print("[1/2] Creando estructura de BD...")
    db.create_all()
    print("  [✓] Tablas creadas")

    # Verificar BD
    from pathlib import Path

    bd_path = Path("instance/almacen.db")

    if bd_path.exists():
        print(f"  [✓] BD existe: {bd_path.stat().st_size} bytes")
    else:
        print(f"  [❌] BD NO se creó")
        sys.exit(1)

    # Contar tablas
    print("\n[2/2] Verificando contenido...")

    from sqlalchemy import text

    try:
        result = db.session.execute(text("SELECT COUNT(*) FROM usuarios"))
        user_count = result.scalar()
        print(f"  • usuarios: {user_count} registros")
    except:
        print(f"  • usuarios: (tabla vacía o no existe)")

    try:
        result = db.session.execute(text("SELECT COUNT(*) FROM productos"))
        prod_count = result.scalar()
        print(f"  • productos: {prod_count} registros")
    except:
        print(f"  • productos: (tabla vacía o no existe)")

    try:
        result = db.session.execute(text("SELECT COUNT(*) FROM requisiciones"))
        req_count = result.scalar()
        print(f"  • requisiciones: {req_count} registros")
    except:
        print(f"  • requisiciones: (tabla vacía o no existe)")

print("\n[✓] Inicialización completada")
print("-" * 80 + "\n")
