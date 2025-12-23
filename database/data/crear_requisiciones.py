#!/usr/bin/env python3
"""
Script para importar requisiciones desde archivo Excel

Uso:
    python crear_requisiciones.py [archivo_excel] [usuario_id]

Ejemplo:
    python crear_requisiciones.py "Formato_Requisicion_REQ251027-001.xlsx" 1

Si no se proporciona usuario_id, se usa el primer usuario disponible (usualmente admin)
"""

import sys
import argparse
import pandas as pd
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app import create_app
from src.models.usuarios import Usuario
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion, DetalleRequisicion
from src.extensions import db


class ImportadorRequisiciones:
    """Importa requisiciones desde archivo Excel"""
    
    def __init__(self, archivo_excel, usuario_id=None):
        self.app = create_app()
        self.app.app_context().push()
        
        self.archivo = Path(archivo_excel)
        self.usuario_id = usuario_id
        self.estadisticas = {
            'requisiciones_creadas': 0,
            'detalles_creados': 0,
            'errores': []
        }
    
    def validar_archivo(self):
        """Valida que el archivo exista y sea accesible"""
        if not self.archivo.exists():
            # Buscar en directorio raiz del proyecto
            archivo_raiz = Path(__file__).parent.parent.parent / self.archivo.name
            if archivo_raiz.exists():
                self.archivo = archivo_raiz
                print(f"✓ Archivo encontrado en: {self.archivo}")
                return True
            else:
                print(f"✗ Archivo no encontrado: {self.archivo}")
                print(f"  Intenté también en: {archivo_raiz}")
                return False
        
        print(f"✓ Archivo encontrado: {self.archivo}")
        return True
    
    def obtener_usuario(self):
        """Obtiene el usuario que creará las requisiciones"""
        if self.usuario_id:
            usuario = Usuario.query.get(self.usuario_id)
            if usuario:
                print(f"✓ Usuario: {usuario.nombre} (ID: {usuario.id})")
                return usuario
            else:
                print(f"✗ Usuario con ID {self.usuario_id} no encontrado")
                return None
        
        # Usar primer usuario disponible
        usuario = Usuario.query.first()
        if usuario:
            print(f"✓ Usuario (automático): {usuario.nombre} (ID: {usuario.id})")
            return usuario
        
        print("✗ No hay usuarios disponibles")
        return None
    
    def leer_excel(self):
        """Lee el archivo Excel y devuelve DataFrame"""
        try:
            df = pd.read_excel(self.archivo)
            print(f"✓ Archivo leído: {len(df)} registros encontrados")
            
            # Mostrar columnas disponibles
            print(f"  Columnas: {', '.join(df.columns.tolist())}")
            
            return df
        except Exception as e:
            print(f"✗ Error al leer Excel: {e}")
            return None
    
    def obtener_valor_columna(self, row, posibles_nombres):
        """Obtiene valor de fila buscando en múltiples nombres de columna"""
        for nombre in posibles_nombres:
            if nombre in row and pd.notna(row[nombre]):
                return row[nombre]
        return None
    
    def importar_requisiciones(self, df, usuario):
        """Importa requisiciones desde DataFrame"""
        print(f"\n[IMPORTACIÓN] Procesando {len(df)} registros...\n")
        
        for idx, row in df.iterrows():
            try:
                # Obtener campos de requisición
                numero_req = self.obtener_valor_columna(
                    row, ['Número Requisición', 'N° Requisición', 'Numero Requisicion', 'numero']
                )
                descripcion = self.obtener_valor_columna(
                    row, ['Descripción', 'Descripcion', 'Motivo', 'descripcion']
                ) or ''
                estado = self.obtener_valor_columna(
                    row, ['Estado', 'estado']
                ) or 'Pendiente'
                
                if not numero_req:
                    print(f"  ⚠ Fila {idx + 2}: Sin número de requisición, omitiendo")
                    self.estadisticas['errores'].append(f"Fila {idx + 2}: Sin número")
                    continue
                
                # Verificar si ya existe
                existe = Requisicion.query.filter_by(numero=numero_req).first()
                if existe:
                    print(f"  ⚠ Fila {idx + 2}: Requisición {numero_req} ya existe")
                    continue
                
                # Crear requisición
                requisicion = Requisicion(
                    numero=numero_req,
                    usuario_id=usuario.id,
                    descripcion=descripcion,
                    estado=estado
                )
                db.session.add(requisicion)
                db.session.flush()  # Obtener ID
                
                self.estadisticas['requisiciones_creadas'] += 1
                
                # Procesar detalles (productos solicitados)
                sku = self.obtener_valor_columna(
                    row, ['SKU Producto', 'SKU', 'Producto', 'sku']
                )
                cantidad = self.obtener_valor_columna(
                    row, ['Cantidad', 'Cantidad Solicitada', 'cantidad']
                )
                
                if sku and cantidad:
                    producto = Producto.query.filter_by(sku=sku).first()
                    if producto:
                        detalle = DetalleRequisicion(
                            requisicion_id=requisicion.id,
                            producto_id=producto.id,
                            cantidad_solicitada=int(cantidad)
                        )
                        db.session.add(detalle)
                        self.estadisticas['detalles_creados'] += 1
                        print(f"  ✓ Fila {idx + 2}: Requisición {numero_req} ({int(cantidad)} x {sku})")
                    else:
                        print(f"  ✗ Fila {idx + 2}: Producto {sku} no encontrado")
                        self.estadisticas['errores'].append(f"Fila {idx + 2}: Producto {sku} no existe")
                else:
                    print(f"  ✓ Fila {idx + 2}: Requisición {numero_req} (sin detalles de producto)")
                
            except Exception as e:
                print(f"  ✗ Fila {idx + 2}: {e}")
                self.estadisticas['errores'].append(f"Fila {idx + 2}: {e}")
                db.session.rollback()
                continue
        
        # Confirmar todos los cambios
        try:
            db.session.commit()
            print(f"\n✓ Cambios guardados en la base de datos")
        except Exception as e:
            print(f"\n✗ Error al guardar: {e}")
            db.session.rollback()
            self.estadisticas['errores'].append(f"Error al guardar: {e}")
    
    def mostrar_resumen(self):
        """Muestra resumen de la importación"""
        print("\n" + "="*60)
        print("RESUMEN DE IMPORTACIÓN DE REQUISICIONES")
        print("="*60)
        
        print(f"\n✓ Resultados:")
        print(f"  - Requisiciones creadas: {self.estadisticas['requisiciones_creadas']}")
        print(f"  - Detalles agregados: {self.estadisticas['detalles_creados']}")
        
        if self.estadisticas['errores']:
            print(f"\n⚠ Incidencias ({len(self.estadisticas['errores'])}):")
            for error in self.estadisticas['errores']:
                print(f"  - {error}")
        else:
            print(f"\n✓ Sin errores")
        
        # Mostrar requisiciones creadas
        requisiciones = Requisicion.query.order_by(Requisicion.id.desc()).limit(
            self.estadisticas['requisiciones_creadas']
        ).all()
        
        if requisiciones:
            print(f"\nRequisiciones importadas:")
            for req in reversed(requisiciones):
                detalles = DetalleRequisicion.query.filter_by(requisicion_id=req.id).count()
                print(f"  - {req.numero} ({detalles} detalles)")
        
        print("\n" + "="*60)
        print(f"Completado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
    
    def ejecutar(self):
        """Ejecuta el proceso completo"""
        print("\n" + "="*60)
        print("IMPORTADOR DE REQUISICIONES")
        print("="*60)
        print(f"Iniciado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Validaciones
        if not self.validar_archivo():
            return False
        
        usuario = self.obtener_usuario()
        if not usuario:
            return False
        
        df = self.leer_excel()
        if df is None or df.empty:
            print("✗ No hay datos para importar")
            return False
        
        # Importar
        print()
        self.importar_requisiciones(df, usuario)
        
        # Resumen
        self.mostrar_resumen()
        
        return len(self.estadisticas['errores']) == 0


def main():
    parser = argparse.ArgumentParser(
        description='Importa requisiciones desde archivo Excel',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Ejemplo de uso:
  python crear_requisiciones.py "Formato_Requisicion_REQ251027-001.xlsx"
  python crear_requisiciones.py "requisiciones.xlsx" --usuario 2

Si no especificas usuario, se usa el primero disponible (usualmente admin).
        '''
    )
    
    parser.add_argument(
        'archivo',
        help='Ruta del archivo Excel a importar'
    )
    
    parser.add_argument(
        '--usuario',
        type=int,
        dest='usuario_id',
        default=None,
        help='ID del usuario que crea las requisiciones (default: primer usuario)'
    )
    
    args = parser.parse_args()
    
    importador = ImportadorRequisiciones(args.archivo, args.usuario_id)
    exito = importador.ejecutar()
    
    sys.exit(0 if exito else 1)


if __name__ == '__main__':
    main()
