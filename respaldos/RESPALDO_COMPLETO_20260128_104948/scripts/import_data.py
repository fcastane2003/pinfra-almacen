"""
Script para importar datos desde CSVs
Almacén PINFRA v2.0
"""
import os
import csv
import sys
import argparse
from datetime import datetime

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from src.models import db
from src.models.usuarios import Usuario, Rol, Area, Turno
from src.models.inventario import Producto, CategoriaProducto, UnidadMedida, Proveedor


def importar_usuarios(csv_path):
    """Importar usuarios desde CSV"""
    print(f"Importando usuarios desde {csv_path}...")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            if not Usuario.query.filter_by(codigo=row['codigo']).first():
                # Mapear rol
                rol = Rol.query.filter_by(codigo=row.get('rol', 'USER')).first()
                if not rol:
                    rol = Rol.query.filter_by(codigo='USER').first()
                
                # Mapear área
                area = Area.query.filter_by(nombre=row.get('area', 'Servicios Generales')).first()
                
                # Mapear turno
                turno = Turno.query.filter_by(nombre=row.get('turno', 'Matutino')).first()
                
                usuario = Usuario(
                    codigo=row['codigo'],
                    nombre=row['nombre'],
                    username=row['codigo'].lower(),
                    rol_id=rol.id if rol else None,
                    area_id=area.id if area else None,
                    turno_id=turno.id if turno else None,
                    activo=int(row.get('activo', 1)) == 1
                )
                usuario.set_password('123456')  # Contraseña por defecto
                db.session.add(usuario)
                count += 1
        
        db.session.commit()
        print(f"[OK] {count} usuarios importados")


def importar_productos(csv_path):
    """Importar productos desde CSV"""
    print(f"Importando productos desde {csv_path}...")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            if not Producto.query.filter_by(sku=row['sku']).first():
                # Mapear categoría
                categoria = CategoriaProducto.query.filter_by(
                    nombre=row.get('categoria', 'Limpieza')
                ).first()
                
                # Mapear unidad
                unidad = UnidadMedida.query.filter_by(
                    codigo=row.get('unidad_default', 'Pza')
                ).first()
                
                producto = Producto(
                    sku=row['sku'],
                    nombre=row['nombre'],
                    descripcion=row.get('descripcion', ''),
                    categoria_id=categoria.id if categoria else None,
                    unidad_medida_id=unidad.id if unidad else None,
                    stock_actual=float(row.get('stock_actual', 0)),
                    stock_minimo=5,
                    stock_maximo=100,
                    activo=True
                )
                db.session.add(producto)
                count += 1
        
        db.session.commit()
        print(f"[OK] {count} productos importados")


def importar_proveedores(csv_path):
    """Importar proveedores desde CSV"""
    print(f"Importando proveedores desde {csv_path}...")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        count = 0
        
        for row in reader:
            if not Proveedor.query.filter_by(codigo=row['codigo']).first():
                proveedor = Proveedor(
                    codigo=row['codigo'],
                    nombre=row['nombre'],
                    dias_entrega=int(row.get('dias_entrega', 5)),
                    activo=True
                )
                db.session.add(proveedor)
                count += 1
        
        db.session.commit()
        print(f"[OK] {count} proveedores importados")


def main():
    parser = argparse.ArgumentParser(description='Importar datos desde CSVs')
    parser.add_argument('--tipo', choices=['usuarios', 'productos', 'proveedores'], required=True,
                       help='Tipo de datos a importar')
    parser.add_argument('--archivo', required=True, help='Ruta al archivo CSV')
    
    args = parser.parse_args()
    
    app = create_app()
    with app.app_context():
        if not os.path.exists(args.archivo):
            print(f"Error: Archivo {args.archivo} no encontrado")
            return
        
        try:
            if args.tipo == 'usuarios':
                importar_usuarios(args.archivo)
            elif args.tipo == 'productos':
                importar_productos(args.archivo)
            elif args.tipo == 'proveedores':
                importar_proveedores(args.archivo)
            
            print("Importación completada exitosamente")
            
        except Exception as e:
            print(f"Error durante la importación: {e}")
            db.session.rollback()


if __name__ == '__main__':
    main()