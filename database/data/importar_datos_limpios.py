#!/usr/bin/env python3
"""
Script para importar SOLO los datos reales (sin contaminar con datos de prueba)

Características:
- Limpia productos ART (datos de prueba) antes de importar
- Importa datos de Excel: usuarios, productos, proveedores, requisiciones
- Verifica que se carguen exactamente los datos requeridos
- Genera reporte detallado de la importación

Requisitos de datos finales:
- 14 usuarios (1 admin + 13 del Excel)
- 74 productos (SOLO del Excel, sin ART)
- 4 proveedores (SOLO del Excel)
- 1 requisición (del Excel)
"""

import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime

# Configurar ruta para importar app
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app import create_app
from src.models.usuarios import Usuario, Rol
from src.models.inventario import Producto
from src.models.compras import Proveedor
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models import db


class ImportadorDatosLimpios:
    """Importa datos reales sin contaminar con seed data"""
    
    def __init__(self):
        self.app = create_app()
        self.app.app_context().push()
        self.estadisticas = {
            'usuarios_creados': 0,
            'productos_creados': 0,
            'proveedores_creados': 0,
            'requisiciones_creadas': 0,
            'productos_art_eliminados': 0,
            'errores': []
        }
    
    def paso_1_limpiar_datos_prueba(self):
        """Elimina productos ART que son datos de prueba"""
        print("\n[PASO 1] Limpiando datos de prueba...")
        try:
            productos_art = Producto.query.filter(Producto.sku.like('ART%')).all()
            cantidad = len(productos_art)
            
            if cantidad > 0:
                for prod in productos_art:
                    db.session.delete(prod)
                db.session.commit()
                print(f"  ✓ Eliminados {cantidad} productos ART")
                self.estadisticas['productos_art_eliminados'] = cantidad
            else:
                print("  ✓ No hay productos ART para eliminar")
        except Exception as e:
            print(f"  ✗ Error al eliminar ART: {e}")
            self.estadisticas['errores'].append(f"Limpieza ART: {e}")
    
    def paso_2_importar_usuarios(self):
        """Importa usuarios desde USUARIOS_INICIALES.xlsx"""
        print("\n[PASO 2] Importando usuarios...")
        try:
            archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'USUARIOS_INICIALES.xlsx'
            
            if not archivo.exists():
                print(f"  ✗ Archivo no encontrado: {archivo}")
                self.estadisticas['errores'].append(f"Archivo usuarios no existe")
                return
            
            df = pd.read_excel(archivo)
            print(f"  Registros en archivo: {len(df)}")
            
            # Obtener rol de usuario normal
            rol_usuario = Rol.query.filter_by(nombre='Usuario').first()
            if not rol_usuario:
                print("  ✗ Rol 'Usuario' no existe")
                self.estadisticas['errores'].append("Rol Usuario no existe")
                return
            
            usuario_creados = 0
            for idx, row in df.iterrows():
                try:
                    # Verificar si ya existe
                    existe = Usuario.query.filter_by(codigo=row['Código']).first()
                    if existe:
                        print(f"    - Usuario {row['Código']} ya existe, omitiendo")
                        continue
                    
                    usuario = Usuario(
                        codigo=row['Código'],
                        nombre=row['Nombre'],
                        email=row['Email'],
                        username=row['Usuario'],
                        rol_id=rol_usuario.id,
                        debe_cambiar_password=True
                    )
                    usuario.set_password('temporal123')  # Contraseña temporal
                    
                    db.session.add(usuario)
                    usuario_creados += 1
                    
                except Exception as e:
                    print(f"    ✗ Error en fila {idx + 2}: {e}")
                    self.estadisticas['errores'].append(f"Usuario fila {idx + 2}: {e}")
            
            db.session.commit()
            print(f"  ✓ Usuarios importados: {usuario_creados}")
            self.estadisticas['usuarios_creados'] = usuario_creados
            
        except Exception as e:
            print(f"  ✗ Error importando usuarios: {e}")
            self.estadisticas['errores'].append(f"Usuarios: {e}")
    
    def paso_3_importar_productos(self):
        """Importa productos desde INVENTARIO_INICIAL.xlsx"""
        print("\n[PASO 3] Importando productos...")
        try:
            archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'INVENTARIO_INICIAL.xlsx'
            
            if not archivo.exists():
                print(f"  ✗ Archivo no encontrado: {archivo}")
                self.estadisticas['errores'].append(f"Archivo inventario no existe")
                return
            
            df = pd.read_excel(archivo)
            print(f"  Registros en archivo: {len(df)}")
            
            productos_creados = 0
            for idx, row in df.iterrows():
                try:
                    # Verificar si ya existe
                    existe = Producto.query.filter_by(sku=row['SKU']).first()
                    if existe:
                        print(f"    - Producto {row['SKU']} ya existe, omitiendo")
                        continue
                    
                    producto = Producto(
                        sku=row['SKU'],
                        nombre=row['Nombre'],
                        descripcion=row.get('Descripción', ''),
                        stock_actual=int(row['Stock Actual']),
                        stock_minimo=int(row['Stock Mínimo']),
                        stock_maximo=int(row['Stock Máximo']),
                        costo_unitario=float(row['Costo Unitario']),
                        activo=True
                    )
                    
                    db.session.add(producto)
                    productos_creados += 1
                    
                except Exception as e:
                    print(f"    ✗ Error en fila {idx + 2}: {e}")
                    self.estadisticas['errores'].append(f"Producto fila {idx + 2}: {e}")
            
            db.session.commit()
            print(f"  ✓ Productos importados: {productos_creados}")
            self.estadisticas['productos_creados'] = productos_creados
            
        except Exception as e:
            print(f"  ✗ Error importando productos: {e}")
            self.estadisticas['errores'].append(f"Productos: {e}")
    
    def paso_4_importar_proveedores(self):
        """Importa proveedores desde PROVEEDORES_INICIALES.xlsx"""
        print("\n[PASO 4] Importando proveedores...")
        try:
            archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'PROVEEDORES_INICIALES.xlsx'
            
            if not archivo.exists():
                print(f"  ✗ Archivo no encontrado: {archivo}")
                self.estadisticas['errores'].append(f"Archivo proveedores no existe")
                return
            
            df = pd.read_excel(archivo)
            print(f"  Registros en archivo: {len(df)}")
            
            proveedores_creados = 0
            for idx, row in df.iterrows():
                try:
                    # Verificar si ya existe
                    existe = Proveedor.query.filter_by(codigo=row['Código']).first()
                    if existe:
                        print(f"    - Proveedor {row['Código']} ya existe, omitiendo")
                        continue
                    
                    proveedor = Proveedor(
                        codigo=row['Código'],
                        nombre=row['Nombre'],
                        contacto=row['Contacto'],
                        email=row['Email'],
                        telefono=row['Teléfono'],
                        activo=True
                    )
                    
                    db.session.add(proveedor)
                    proveedores_creados += 1
                    
                except Exception as e:
                    print(f"    ✗ Error en fila {idx + 2}: {e}")
                    self.estadisticas['errores'].append(f"Proveedor fila {idx + 2}: {e}")
            
            db.session.commit()
            print(f"  ✓ Proveedores importados: {proveedores_creados}")
            self.estadisticas['proveedores_creados'] = proveedores_creados
            
        except Exception as e:
            print(f"  ✗ Error importando proveedores: {e}")
            self.estadisticas['errores'].append(f"Proveedores: {e}")
    
    def paso_5_importar_requisiciones(self):
        """Importa requisiciones desde archivo de formato"""
        print("\n[PASO 5] Importando requisiciones...")
        try:
            archivo = Path(__file__).parent.parent.parent / 'datos_iniciales' / 'Formato_Requisicion_REQ251027-001.xlsx'
            
            if not archivo.exists():
                print(f"  ⚠ Archivo de requisición no encontrado: {archivo}")
                print("    Se puede importar manualmente después")
                return
            
            df = pd.read_excel(archivo)
            print(f"  Registros en archivo: {len(df)}")
            
            # Obtener usuario creador (admin o primero disponible)
            usuario = Usuario.query.first()
            if not usuario:
                print("  ✗ No hay usuarios disponibles para crear requisición")
                return
            
            requisiciones_creadas = 0
            for idx, row in df.iterrows():
                try:
                    numero_req = row.get('Número Requisición', row.get('N° Requisición'))
                    
                    # Verificar si ya existe
                    existe = Requisicion.query.filter_by(numero=numero_req).first()
                    if existe:
                        print(f"    - Requisición {numero_req} ya existe, omitiendo")
                        continue
                    
                    # Obtener producto
                    sku = row.get('SKU Producto', row.get('SKU'))
                    producto = Producto.query.filter_by(sku=sku).first()
                    if not producto:
                        print(f"    ✗ Producto {sku} no encontrado en fila {idx + 2}")
                        continue
                    
                    requisicion = Requisicion(
                        numero=numero_req,
                        usuario_id=usuario.id,
                        descripcion=row.get('Descripción', ''),
                        estado='Pendiente'
                    )
                    
                    db.session.add(requisicion)
                    db.session.flush()  # Obtener ID
                    
                    # Agregar detalles
                    detalle = DetalleRequisicion(
                        requisicion_id=requisicion.id,
                        producto_id=producto.id,
                        cantidad_solicitada=int(row.get('Cantidad', 1))
                    )
                    db.session.add(detalle)
                    requisiciones_creadas += 1
                    
                except Exception as e:
                    print(f"    ✗ Error en fila {idx + 2}: {e}")
                    self.estadisticas['errores'].append(f"Requisición fila {idx + 2}: {e}")
            
            db.session.commit()
            print(f"  ✓ Requisiciones importadas: {requisiciones_creadas}")
            self.estadisticas['requisiciones_creadas'] = requisiciones_creadas
            
        except Exception as e:
            print(f"  ✗ Error importando requisiciones: {e}")
            self.estadisticas['errores'].append(f"Requisiciones: {e}")
    
    def verificar_datos_finales(self):
        """Verifica que los datos cumplan con los requisitos"""
        print("\n[VERIFICACIÓN] Estado final de la base de datos")
        
        usuarios_totales = Usuario.query.count()
        productos_totales = Producto.query.count()
        proveedores_totales = Proveedor.query.count()
        requisiciones_totales = Requisicion.query.count()
        
        print(f"\n  Usuarios: {usuarios_totales} (esperado: 14)")
        print(f"  Productos: {productos_totales} (esperado: 74)")
        print(f"  Proveedores: {proveedores_totales} (esperado: 4)")
        print(f"  Requisiciones: {requisiciones_totales} (esperado: 1)")
        
        # Verificar detalles
        usuarios_excel = Usuario.query.count() - 1  # -1 admin
        productos_art = Producto.query.filter(Producto.sku.like('ART%')).count()
        
        print(f"\n  Detalles:")
        print(f"    - Usuarios ART: {productos_art} (esperado: 0)")
        print(f"    - Usuarios Excel: {usuarios_excel} (esperado: 13)")
        
        return usuarios_totales, productos_totales, proveedores_totales, requisiciones_totales
    
    def mostrar_resumen(self):
        """Muestra resumen completo de la importación"""
        print("\n" + "="*60)
        print("RESUMEN DE IMPORTACIÓN")
        print("="*60)
        
        print(f"\n✓ Operaciones completadas:")
        print(f"  - Productos ART eliminados: {self.estadisticas['productos_art_eliminados']}")
        print(f"  - Usuarios creados: {self.estadisticas['usuarios_creados']}")
        print(f"  - Productos creados: {self.estadisticas['productos_creados']}")
        print(f"  - Proveedores creados: {self.estadisticas['proveedores_creados']}")
        print(f"  - Requisiciones creadas: {self.estadisticas['requisiciones_creadas']}")
        
        if self.estadisticas['errores']:
            print(f"\n✗ Errores ({len(self.estadisticas['errores'])}):")
            for error in self.estadisticas['errores']:
                print(f"  - {error}")
        else:
            print(f"\n✓ Sin errores")
        
        # Verificación final
        self.verificar_datos_finales()
        
        print("\n" + "="*60)
        print(f"Importación completada: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
    
    def ejecutar(self):
        """Ejecuta el proceso completo de importación"""
        print("\n" + "="*60)
        print("IMPORTADOR DE DATOS LIMPIOS")
        print("="*60)
        print(f"Iniciado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            self.paso_1_limpiar_datos_prueba()
            self.paso_2_importar_usuarios()
            self.paso_3_importar_productos()
            self.paso_4_importar_proveedores()
            self.paso_5_importar_requisiciones()
            
            self.mostrar_resumen()
            
        except Exception as e:
            print(f"\n✗ Error fatal: {e}")
            db.session.rollback()
            raise


if __name__ == '__main__':
    importador = ImportadorDatosLimpios()
    importador.ejecutar()
