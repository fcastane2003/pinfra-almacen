#!/usr/bin/env python3
"""
Script mejorado para importar datos limpios
- Detecta automáticamente nombres de columnas (case-insensitive)
- Importa solo datos reales sin contaminar
"""

import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app import create_app
from src.models.usuarios import Usuario, Rol
from src.models.inventario import Producto
from src.models.compras import Proveedor
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models import db


def normalizar_columnas(df):
    """Normaliza nombres de columnas a minúsculas sin espacios"""
    df.columns = df.columns.str.lower().str.strip()
    return df


def obtener_columna(df, *posibles_nombres):
    """Obtiene la primera columna que existe con alguno de los nombres dados"""
    columnas = df.columns.str.lower()
    for nombre in posibles_nombres:
        nombre_normalizado = nombre.lower().strip()
        for col in columnas:
            if nombre_normalizado in col or col in nombre_normalizado:
                return df.columns[columnas.get_loc(col)]
    return None


app = create_app()
app.app_context().push()

print("\n" + "=" * 70)
print("IMPORTADOR DE DATOS LIMPIOS - VERSIÓN 2")
print("=" * 70)

stats = {'usuarios': 0, 'productos': 0, 'proveedores': 0, 'requisiciones': 0, 'art_eliminados': 0}

# PASO 1: Eliminar productos ART
print("\n[PASO 1] Eliminando productos ART...")
try:
    productos_art = Producto.query.filter(Producto.sku.like('ART%')).all()
    if productos_art:
        for prod in productos_art:
            db.session.delete(prod)
        db.session.commit()
        stats['art_eliminados'] = len(productos_art)
        print(f"  [OK] Eliminados {len(productos_art)} productos ART")
    else:
        print("  [OK] No hay productos ART para eliminar")
except Exception as e:
    print(f"  [ERROR] {e}")

# PASO 2: Importar usuarios
print("\n[PASO 2] Importando usuarios...")
try:
    archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'USUARIOS_INICIALES.xlsx'
    df = pd.read_excel(archivo)
    df = normalizar_columnas(df)
    
    rol = Rol.query.filter_by(nombre='Usuario').first()
    
    col_codigo = obtener_columna(df, 'codigo')
    col_nombre = obtener_columna(df, 'nombre')
    col_email = obtener_columna(df, 'email')
    col_username = obtener_columna(df, 'username', 'login')
    
    print(f"  Detectadas columnas: codigo={col_codigo}, nombre={col_nombre}, email={col_email}, username={col_username}")
    
    for idx, row in df.iterrows():
        try:
            codigo = str(row[col_codigo]).strip()
            existe = Usuario.query.filter_by(codigo=codigo).first()
            if existe:
                continue
            
            usuario = Usuario(
                codigo=codigo,
                nombre=str(row[col_nombre]).strip(),
                email=str(row[col_email]).strip(),
                username=str(row[col_username]).strip(),
                rol_id=rol.id
            )
            usuario.set_password('temporal123')
            db.session.add(usuario)
            stats['usuarios'] += 1
        except Exception as e:
            print(f"    [SKIP] Fila {idx + 2}: {e}")
    
    db.session.commit()
    print(f"  [OK] Importados {stats['usuarios']} usuarios")
except Exception as e:
    print(f"  [ERROR] {e}")

# PASO 3: Importar productos
print("\n[PASO 3] Importando productos...")
try:
    archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'INVENTARIO_INICIAL.xlsx'
    df = pd.read_excel(archivo)
    df = normalizar_columnas(df)
    
    col_sku = obtener_columna(df, 'sku', 'código')
    col_nombre = obtener_columna(df, 'nombre', 'producto')
    col_descripcion = obtener_columna(df, 'descripción')
    col_stock_inicial = obtener_columna(df, 'stock inicial', 'stock')
    col_stock_minimo = obtener_columna(df, 'stock mínimo', 'minimo')
    col_stock_maximo = obtener_columna(df, 'stock máximo', 'maximo')
    col_costo = obtener_columna(df, 'costo', 'unitario')
    
    print(f"  Detectadas columnas: sku={col_sku}, nombre={col_nombre}, stock_inicial={col_stock_inicial}")
    
    for idx, row in df.iterrows():
        try:
            sku = str(row[col_sku]).strip()
            existe = Producto.query.filter_by(sku=sku).first()
            if existe:
                continue
            
            producto = Producto(
                sku=sku,
                nombre=str(row[col_nombre]).strip(),
                descripcion=str(row.get(col_descripcion, '')).strip() if col_descripcion else '',
                stock_actual=float(row[col_stock_inicial]) if col_stock_inicial else 0,
                stock_minimo=float(row[col_stock_minimo]) if col_stock_minimo else 0,
                stock_maximo=float(row[col_stock_maximo]) if col_stock_maximo else 0,
                costo_unitario=float(row[col_costo]) if col_costo else 0
            )
            db.session.add(producto)
            stats['productos'] += 1
        except Exception as e:
            print(f"    [SKIP] Fila {idx + 2}: {e}")
    
    db.session.commit()
    print(f"  [OK] Importados {stats['productos']} productos")
except Exception as e:
    print(f"  [ERROR] {e}")

# PASO 4: Importar proveedores
print("\n[PASO 4] Importando proveedores...")
try:
    archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'PROVEEDORES_INICIALES.xlsx'
    df = pd.read_excel(archivo)
    df = normalizar_columnas(df)
    
    col_codigo = obtener_columna(df, 'codigo')
    col_nombre = obtener_columna(df, 'nombre', 'empresa')
    col_contacto = obtener_columna(df, 'contacto')
    col_email = obtener_columna(df, 'email')
    col_telefono = obtener_columna(df, 'teléfono', 'telefono', 'phone')
    
    print(f"  Detectadas columnas: codigo={col_codigo}, nombre={col_nombre}, contacto={col_contacto}")
    
    for idx, row in df.iterrows():
        try:
            codigo = str(row[col_codigo]).strip()
            existe = Proveedor.query.filter_by(codigo=codigo).first()
            if existe:
                continue
            
            proveedor = Proveedor(
                codigo=codigo,
                nombre=str(row[col_nombre]).strip(),
                contacto=str(row.get(col_contacto, '')).strip() if col_contacto else '',
                email=str(row.get(col_email, '')).strip() if col_email else '',
                telefono=str(row.get(col_telefono, '')).strip() if col_telefono else ''
            )
            db.session.add(proveedor)
            stats['proveedores'] += 1
        except Exception as e:
            print(f"    [SKIP] Fila {idx + 2}: {e}")
    
    db.session.commit()
    print(f"  [OK] Importados {stats['proveedores']} proveedores")
except Exception as e:
    print(f"  [ERROR] {e}")

# VERIFICACIÓN
print("\n" + "=" * 70)
print("VERIFICACIÓN FINAL")
print("=" * 70)

usuarios_actuales = Usuario.query.count()
productos_actuales = Producto.query.count()
proveedores_actuales = Proveedor.query.count()
requisiciones_actuales = Requisicion.query.count()

print(f"\nDatos en la base de datos:")
print(f"  Usuarios:      {usuarios_actuales} (esperado: 14)")
print(f"  Productos:     {productos_actuales} (esperado: 74)")
print(f"  Proveedores:   {proveedores_actuales} (esperado: 4)")
print(f"  Requisiciones: {requisiciones_actuales} (esperado: 1)")

print(f"\nImportación realizada:")
print(f"  Usuarios:      +{stats['usuarios']}")
print(f"  Productos:     +{stats['productos']}")
print(f"  Proveedores:   +{stats['proveedores']}")
print(f"  ART eliminados: {stats['art_eliminados']}")

print("\n" + "=" * 70)
print("Proceso completado")
print("=" * 70)
