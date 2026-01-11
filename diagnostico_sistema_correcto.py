#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DIAGNOSTICO COMPLETO DEL SISTEMA
Verifica todos los modulos y componentes del almacen
Windows-compatible version (ASCII only - no Unicode)
"""

import sys
from pathlib import Path
from datetime import datetime

print("\n" + "=" * 70)
print("DIAGNOSTICO COMPLETO DEL SISTEMA")
print("Almacen - Inventario PINFRA")
print("=" * 70 + "\n")

# ============================================================================
# PASO 1: Verificar importaciones principales
# ============================================================================
print("[PASO 1] Verificando importaciones principales...")
try:
    from app import app, db

    print("  [OK] Flask app y SQLAlchemy importados")
except Exception as e:
    print(f"  [ERROR] No se pudo importar app: {e}")
    sys.exit(1)

# ============================================================================
# PASO 2: Verificar conexion a BD y tablas
# ============================================================================
print("\n[PASO 2] Verificando Base de Datos...")
try:
    with app.app_context():
        from sqlalchemy import inspect, text

        inspector = inspect(db.engine)
        tables = inspector.get_table_names()

        print(f"  [OK] BD conectada correctamente")
        print(f"  [OK] Total de tablas en BD: {len(tables)}")
        print(f"  Tablas: {', '.join(sorted(tables[:5]))}... (+{len(tables)-5})")

except Exception as e:
    print(f"  [ERROR] Problema con BD: {e}")
    sys.exit(1)

# ============================================================================
# PASO 3: Verificar modelos principales
# ============================================================================
print("\n[PASO 3] Verificando modelos...")
modelos_a_verificar = [
    ("Requisicion", "src.models.requisiciones"),
    ("OrdenCompra", "src.models.compras"),
    ("Factura", "src.models.compras"),
    ("Proveedor", "src.models.compras"),
    ("Producto", "src.models.inventario"),
    ("Inventario", "src.models.inventario"),
    ("Usuario", "src.models.usuarios"),
]

modelos_ok = []
modelos_error = []

for modelo_name, modulo in modelos_a_verificar:
    try:
        exec(f"from {modulo} import {modelo_name}")
        modelos_ok.append(modelo_name)
        print(f"  [OK] {modelo_name} importado de {modulo}")
    except Exception as e:
        modelos_error.append((modelo_name, str(e)))
        print(f"  [ERROR] {modelo_name}: {e}")

print(f"\n  Resumen: {len(modelos_ok)} modelos OK, {len(modelos_error)} con error")

# ============================================================================
# PASO 4: Contar registros en tablas principales
# ============================================================================
print("\n[PASO 4] Contando registros en tablas principales...")

with app.app_context():
    try:
        from sqlalchemy import text

        tablas_contar = {
            "requisiciones": "Requisiciones",
            "ordenes_compra": "Ordenes de Compra",
            "facturas": "Facturas",
            "proveedores": "Proveedores",
            "productos": "Productos",
            "inventario": "Inventario",
            "usuarios": "Usuarios",
        }

        for tabla, nombre in tablas_contar.items():
            try:
                resultado = db.session.execute(
                    text(f"SELECT COUNT(*) as cnt FROM {tabla}")
                )
                count = resultado.scalar()
                print(f"  [OK] {nombre}: {count} registros")
            except Exception as e:
                print(f"  [INFO] {nombre}: tabla no encontrada o inaccesible")

    except Exception as e:
        print(f"  [ERROR] Problema contando registros: {e}")

# ============================================================================
# PASO 5: Verificar blueprints registrados
# ============================================================================
print("\n[PASO 5] Verificando blueprints registrados...")

try:
    with app.app_context():
        blueprints = app.blueprints
        print(f"  [OK] Total de blueprints: {len(blueprints)}")

        # Agrupar por categoria
        categorias = {
            "auth": [],
            "inventario": [],
            "compras": [],
            "usuarios": [],
            "otros": [],
        }

        for bp_name in blueprints:
            if "auth" in bp_name:
                categorias["auth"].append(bp_name)
            elif "inventario" in bp_name:
                categorias["inventario"].append(bp_name)
            elif (
                "compra" in bp_name
                or "orden" in bp_name
                or "factura" in bp_name
                or "proveedor" in bp_name
            ):
                categorias["compras"].append(bp_name)
            elif "usuario" in bp_name or "rol" in bp_name or "permiso" in bp_name:
                categorias["usuarios"].append(bp_name)
            else:
                categorias["otros"].append(bp_name)

        for cat, bps in categorias.items():
            if bps:
                print(f"    {cat}: {', '.join(bps)}")

except Exception as e:
    print(f"  [ERROR] Problema verificando blueprints: {e}")

# ============================================================================
# PASO 6: Diagnostico por modulo
# ============================================================================
print("\n[PASO 6] Diagnostico detallado por modulo...\n")

modulos = {
    "INVENTARIO": {
        "tablas": [
            "productos",
            "categorias_productos",
            "marcas",
            "unidades_medida",
            "inventario",
        ],
        "modelos": [
            "Producto",
            "Inventario",
            "Marca",
            "CategoriaProducto",
            "UnidadMedida",
        ],
    },
    "REQUISICIONES": {
        "tablas": ["requisiciones", "detalles_requisicion"],
        "modelos": ["Requisicion"],
    },
    "COMPRAS": {
        "tablas": [
            "ordenes_compra",
            "detalles_orden_compra",
            "facturas",
            "detalles_factura",
            "proveedores",
        ],
        "modelos": ["OrdenCompra", "Factura", "Proveedor"],
    },
    "USUARIOS": {
        "tablas": ["usuarios", "roles", "permisos"],
        "modelos": ["Usuario"],
    },
}

with app.app_context():
    for modulo_nombre, config in modulos.items():
        print(f"Modulo: {modulo_nombre}")
        print("-" * 50)

        # Verificar tablas
        tablas_ok = 0
        tablas_error = 0
        for tabla in config["tablas"]:
            try:
                resultado = db.session.execute(
                    text(f"SELECT COUNT(*) as cnt FROM {tabla}")
                )
                count = resultado.scalar()
                print(f"  [OK] Tabla '{tabla}': {count} registros")
                tablas_ok += 1
            except Exception as e:
                print(f"  [ERROR] Tabla '{tabla}': no accesible")
                tablas_error += 1

        print(f"  Resumen: {tablas_ok} tablas OK, {tablas_error} con error")
        print()

# ============================================================================
# PASO 7: Verificaciones finales
# ============================================================================
print("\n[PASO 7] Verificaciones finales de salud...")

checks_ok = 0
checks_error = 0

# Check 1: Base de datos accesible
try:
    with app.app_context():
        db.session.execute(text("SELECT 1"))
    print("  [OK] Base de datos accesible")
    checks_ok += 1
except Exception as e:
    print(f"  [ERROR] Base de datos no accesible: {e}")
    checks_error += 1

# Check 2: App configurada
try:
    assert app.config is not None
    print("  [OK] Configuracion de Flask OK")
    checks_ok += 1
except Exception as e:
    print(f"  [ERROR] Configuracion de Flask: {e}")
    checks_error += 1

# Check 3: Blueprints cargados
try:
    assert len(app.blueprints) > 0
    print(f"  [OK] {len(app.blueprints)} blueprints cargados")
    checks_ok += 1
except Exception as e:
    print(f"  [ERROR] Blueprints no cargados: {e}")
    checks_error += 1

# ============================================================================
# RESUMEN FINAL
# ============================================================================
print("\n" + "=" * 70)
print("RESUMEN DEL DIAGNOSTICO")
print("=" * 70)
print(f"Modelos importados: {len(modelos_ok)}/{len(modelos_a_verificar)}")
print(f"Verificaciones finales: {checks_ok}/3 OK")
print()

if checks_error == 0 and len(modelos_error) == 0:
    print("ESTADO: SISTEMA OPERATIVO Y LISTO PARA MEJORAS")
else:
    print("ESTADO: REVISAR ERRORES IDENTIFICADOS ARRIBA")

print("\n" + "=" * 70 + "\n")
