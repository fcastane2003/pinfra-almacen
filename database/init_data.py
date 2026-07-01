"""
Script para inicializar datos en la base de datos
Carga datos desde CSV y crea datos base del sistema
"""
import os
import csv
from datetime import datetime
from src.models import (
    db, Rol, Usuario, Area, Turno, RolPrivilegio,
    Marca, CategoriaProducto, UnidadMedida, Producto,
    Proveedor
)


def init_db_data(app):
    """Inicializar base de datos con datos base"""
    
    with app.app_context():
        print("\n🔄 Inicializando datos del sistema...")
        
        # 1. Crear turnos
        print("  • Creando turnos...")
        turnos_data = [
            {'nombre': 'Matutino', 'hora_inicio': '07:00', 'hora_fin': '15:00'},
            {'nombre': 'Vespertino', 'hora_inicio': '15:00', 'hora_fin': '23:00'},
        ]
        
        for turno_data in turnos_data:
            if not Turno.query.filter_by(nombre=turno_data['nombre']).first():
                turno = Turno(**turno_data)
                db.session.add(turno)
        db.session.commit()
        
        # 2. Crear áreas
        print("  • Creando áreas...")
        areas_data = [
            {'nombre': 'Servicios Generales', 'descripcion': 'Área de servicios generales'},
            {'nombre': 'Intendencia', 'descripcion': 'Área de intendencia'},
            {'nombre': 'Mantenimiento', 'descripcion': 'Área de mantenimiento'},
        ]
        
        for area_data in areas_data:
            if not Area.query.filter_by(nombre=area_data['nombre']).first():
                area = Area(**area_data)
                db.session.add(area)
        db.session.commit()
        
        # 2.1. Crear más áreas críticas
        print("  • Creando áreas adicionales...")
        areas_adicionales = [
            {'nombre': 'Producción', 'descripcion': 'Área de producción'},
            {'nombre': 'Calidad', 'descripcion': 'Área de control de calidad'},
            {'nombre': 'Logística', 'descripcion': 'Área de logística'},
        ]
        
        for area_data in areas_adicionales:
            if not Area.query.filter_by(nombre=area_data['nombre']).first():
                area = Area(**area_data)
                db.session.add(area)
        db.session.commit()
        
        # 3. Crear roles
        print("  • Creando roles...")
        roles_data = [
            {
                'codigo': 'ADMIN',
                'nombre': 'Administrador',
                'descripcion': 'Acceso total al sistema',
                'nivel_jerarquia': 1
            },
            {
                'codigo': 'COORD',
                'nombre': 'Coordinador',
                'descripcion': 'Coordinador de servicios',
                'nivel_jerarquia': 2
            },
            {
                'codigo': 'SUPER',
                'nombre': 'Supervisor',
                'descripcion': 'Supervisor de operaciones',
                'nivel_jerarquia': 3
            },
            {
                'codigo': 'ALMAC',
                'nombre': 'Almacén',
                'descripcion': 'Personal de almacén',
                'nivel_jerarquia': 4
            },
            {
                'codigo': 'USER',
                'nombre': 'Usuario',
                'descripcion': 'Usuario regular',
                'nivel_jerarquia': 5
            },
            {
                'codigo': 'SUP_MANT',
                'nombre': 'Supervisor de Mantenimiento',
                'descripcion': 'Supervisor responsable de mantenimiento',
                'nivel_jerarquia': 6
            },
            {
                'codigo': 'MANT',
                'nombre': 'Mantenimiento',
                'descripcion': 'Personal de mantenimiento',
                'nivel_jerarquia': 7
            },
            {
                'codigo': 'SERV_GEN',
                'nombre': 'Servicios Generales',
                'descripcion': 'Crea requisiciones y selecciona cotizaciones',
                'nivel_jerarquia': 3
            },
            {
                'codigo': 'JEFE_COMPRAS',
                'nombre': 'Jefe de Compras',
                'descripcion': 'Gestiona órdenes de compra y proveedores',
                'nivel_jerarquia': 2
            },
            {
                'codigo': 'CXP',
                'nombre': 'Cuentas por Pagar',
                'descripcion': 'Aprueba compras y ejecuta pagos',
                'nivel_jerarquia': 2
            },
        ]
        
        for rol_data in roles_data:
            if not Rol.query.filter_by(codigo=rol_data['codigo']).first():
                rol = Rol(**rol_data)
                db.session.add(rol)
        db.session.commit()
        
        # 4. Asignar privilegio de lectura de requisiciones a todos los roles
        print("  • Asignando privilegio de lectura de requisiciones a todos los roles...")
        for rol in Rol.query.all():
            existe = RolPrivilegio.query.filter_by(rol_id=rol.id, modulo='requisiciones', accion='leer').first()
            if not existe:
                priv = RolPrivilegio(rol_id=rol.id, modulo='requisiciones', accion='leer', permitido=True)
                db.session.add(priv)
        db.session.commit()

        # 4.1. Asignar privilegios base a nuevos roles de proceso de compra
        print("  • Asignando privilegios base a roles del proceso de compra...")
        privilegios_por_rol = {
            'SERV_GEN': [
                ('requisiciones', 'leer'),
                ('requisiciones', 'crear'),
                ('requisiciones', 'actualizar'),
                ('compras', 'leer'),
                ('proveedores', 'leer'),
                ('proceso_compra', 'leer'),
                ('proceso_compra', 'crear'),
                ('proceso_compra', 'actualizar')
            ],
            'JEFE_COMPRAS': [
                ('compras', 'leer'),
                ('compras', 'crear'),
                ('compras', 'actualizar'),
                ('proveedores', 'leer'),
                ('proveedores', 'crear'),
                ('proveedores', 'actualizar'),
                ('facturas', 'leer'),
                ('facturas', 'crear'),
                ('proceso_compra', 'leer'),
                ('proceso_compra', 'actualizar')
            ],
            'CXP': [
                ('compras', 'leer'),
                ('facturas', 'leer'),
                ('facturas', 'actualizar'),
                ('pagos', 'leer'),
                ('pagos', 'crear'),
                ('pagos', 'actualizar'),
                ('proceso_compra', 'leer'),
                ('proceso_compra', 'actualizar')
            ]
        }

        for rol_codigo, permisos in privilegios_por_rol.items():
            rol = Rol.query.filter_by(codigo=rol_codigo).first()
            if not rol:
                continue

            for modulo, accion in permisos:
                existe = RolPrivilegio.query.filter_by(
                    rol_id=rol.id,
                    modulo=modulo,
                    accion=accion
                ).first()
                if not existe:
                    db.session.add(
                        RolPrivilegio(
                            rol_id=rol.id,
                            modulo=modulo,
                            accion=accion,
                            permitido=True
                        )
                    )
        db.session.commit()
        
        # 5. Crear usuario administrador
        print("  • Creando usuario administrador...")
        admin = Usuario.query.filter_by(username='admin').first()
        if not admin:
            admin_rol = Rol.query.filter_by(codigo='ADMIN').first()
            admin = Usuario(
                codigo='ADMIN-001',
                nombre='Administrador del Sistema',
                email='admin@pinfra.com',
                username='admin',
                rol_id=admin_rol.id,
                activo=True
            )
            admin.set_password('admin123')
            db.session.add(admin)
        db.session.commit()
        
        # 5. Cargar usuarios desde CSV
        print("  • Cargando usuarios desde CSV...")
        usuarios_csv = 'CARPETA PARA NUEVO PROYECTO/usuarios.csv'
        if os.path.exists(usuarios_csv):
            with open(usuarios_csv, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if not Usuario.query.filter_by(codigo=row['codigo']).first():
                        # Mapear rol
                        rol_nombre = row['rol'] if 'rol' in row else row.get('perfil', '')
                        if 'Coordinador' in rol_nombre:
                            rol = Rol.query.filter_by(codigo='COORD').first()
                        elif 'Supervisor de Mantenimiento' in rol_nombre:
                            rol = Rol.query.filter_by(codigo='SUP_MANT').first()
                        elif 'Mantenimiento' == rol_nombre:
                            rol = Rol.query.filter_by(codigo='MANT').first()
                        elif 'Supervisor' in rol_nombre:
                            rol = Rol.query.filter_by(codigo='SUPER').first()
                        elif 'Almacén' in rol_nombre or 'Francisco' in row['nombre']:
                            rol = Rol.query.filter_by(codigo='ALMAC').first()
                        else:
                            rol = Rol.query.filter_by(codigo='USER').first()

                        # Mapear turno
                        turno = Turno.query.filter_by(nombre=row['turno']).first()

                        # Mapear área
                        area = Area.query.filter_by(nombre=row.get('area', 'Servicios Generales')).first()

                        usuario = Usuario(
                            codigo=row['codigo'],
                            nombre=row['nombre'],
                            username=row['codigo'].lower(),
                            rol_id=rol.id,
                            area_id=area.id,
                            turno_id=turno.id,
                            activo=int(row.get('activo', 1)) == 1
                        )
                        usuario.set_password('123456')  # Contraseña por defecto
                        db.session.add(usuario)
            db.session.commit()
            print(f"    ✓ {Usuario.query.count()} usuarios cargados")
        
        # 6. Crear categorías de productos
        print("  • Creando categorías de productos...")
        categorias_data = [
            {'nombre': 'Limpieza', 'descripcion': 'Productos de limpieza'},
            {'nombre': 'Mantenimiento', 'descripcion': 'Productos de mantenimiento'},
            {'nombre': 'Oficina', 'descripcion': 'Materiales de oficina'},
            {'nombre': 'Seguridad', 'descripcion': 'Equipos de seguridad'},
            {'nombre': 'Herramientas', 'descripcion': 'Herramientas y accesorios'},
        ]
        
        for cat_data in categorias_data:
            if not CategoriaProducto.query.filter_by(nombre=cat_data['nombre']).first():
                cat = CategoriaProducto(**cat_data)
                db.session.add(cat)
        db.session.commit()
        
        # 7. Crear unidades de medida
        print("  • Creando unidades de medida...")
        unidades_data = [
            {'codigo': 'Lt', 'nombre': 'Litro'},
            {'codigo': 'Pza', 'nombre': 'Pieza'},
            {'codigo': 'Kg', 'nombre': 'Kilogramo'},
            {'codigo': 'ml', 'nombre': 'Mililitro'},
            {'codigo': 'Mt', 'nombre': 'Metro'},
            {'codigo': 'Cj', 'nombre': 'Caja'},
        ]
        
        for und_data in unidades_data:
            if not UnidadMedida.query.filter_by(codigo=und_data['codigo']).first():
                und = UnidadMedida(**und_data)
                db.session.add(und)
        db.session.commit()
        
        # 8. Cargar productos desde CSV
        print("  • Cargando productos desde CSV...")
        articulos_csv = 'CARPETA PARA NUEVO PROYECTO/articulos.csv'
        if os.path.exists(articulos_csv):
            with open(articulos_csv, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if not Producto.query.filter_by(sku=row['sku']).first():
                        # Mapear categoría
                        cat_nombre = row.get('categoria', 'Limpieza')
                        categoria = CategoriaProducto.query.filter_by(
                            nombre=cat_nombre
                        ).first()
                        
                        # Mapear unidad
                        unidad_code = row.get('unidad_default', 'Pza')
                        unidad = UnidadMedida.query.filter_by(
                            codigo=unidad_code
                        ).first()
                        
                        producto = Producto(
                            sku=row['sku'],
                            nombre=row['nombre'],
                            descripcion=row.get('descripcion', ''),
                            marca_id=None,  # Se pueden agregar después
                            categoria_id=categoria.id,
                            unidad_medida_id=unidad.id,
                            stock_actual=float(row.get('stock_actual', 0)),
                            stock_minimo=5,
                            stock_maximo=100,
                            activo=True
                        )
                        db.session.add(producto)
            db.session.commit()
            print(f"    ✓ {Producto.query.count()} productos cargados")
        
        # 8.1. Crear productos manuales críticos
        print("  • Creando productos críticos manuales...")
        productos_criticos = [
            {'sku': 'LIM001', 'nombre': 'Jabón Líquido', 'categoria': 'Limpieza', 'unidad': 'Lt', 'stock': 50, 'min': 10, 'max': 200},
            {'sku': 'MAN001', 'nombre': 'Aceite para Maquinaria', 'categoria': 'Mantenimiento', 'unidad': 'Lt', 'stock': 20, 'min': 5, 'max': 100},
            {'sku': 'OFI001', 'nombre': 'Papel Bond', 'categoria': 'Oficina', 'unidad': 'Pza', 'stock': 100, 'min': 20, 'max': 500},
            {'sku': 'SEG001', 'nombre': 'Guantes de Seguridad', 'categoria': 'Seguridad', 'unidad': 'Pza', 'stock': 30, 'min': 10, 'max': 150},
        ]
        
        for prod_data in productos_criticos:
            if not Producto.query.filter_by(sku=prod_data['sku']).first():
                categoria = CategoriaProducto.query.filter_by(nombre=prod_data['categoria']).first()
                unidad = UnidadMedida.query.filter_by(codigo=prod_data['unidad']).first()
                if categoria and unidad:
                    producto = Producto(
                        sku=prod_data['sku'],
                        nombre=prod_data['nombre'],
                        categoria_id=categoria.id,
                        unidad_medida_id=unidad.id,
                        stock_actual=prod_data['stock'],
                        stock_minimo=prod_data['min'],
                        stock_maximo=prod_data['max'],
                        activo=True
                    )
                    db.session.add(producto)
        db.session.commit()
        
        # 9. Cargar proveedores desde CSV
        print("  • Cargando proveedores desde CSV...")
        proveedores_csv = 'CARPETA PARA NUEVO PROYECTO/proveedores.csv'
        if os.path.exists(proveedores_csv):
            with open(proveedores_csv, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if not Proveedor.query.filter_by(codigo=row['codigo']).first():
                        proveedor = Proveedor(
                            codigo=row['codigo'],
                            nombre=row['nombre'],
                            dias_entrega=5,
                            activo=True
                        )
                        db.session.add(proveedor)
            db.session.commit()
            print(f"    ✓ {Proveedor.query.count()} proveedores cargados")
        
        # 9.1. Crear proveedores críticos manuales
        print("  • Creando proveedores críticos manuales...")
        proveedores_criticos = [
            {'codigo': 'PROV001', 'nombre': 'Proveedor Limpieza SA', 'dias_entrega': 3},
            {'codigo': 'PROV002', 'nombre': 'Mantenimiento Industrial Ltda', 'dias_entrega': 5},
            {'codigo': 'PROV003', 'nombre': 'Oficina Plus', 'dias_entrega': 2},
        ]
        
        for prov_data in proveedores_criticos:
            if not Proveedor.query.filter_by(codigo=prov_data['codigo']).first():
                proveedor = Proveedor(
                    codigo=prov_data['codigo'],
                    nombre=prov_data['nombre'],
                    dias_entrega=prov_data['dias_entrega'],
                    activo=True
                )
                db.session.add(proveedor)
        db.session.commit()
        
        print("\n✅ Base de datos inicializada correctamente\n")


if __name__ == '__main__':
    from app import create_app
    app = create_app()
    init_db_data(app)
    # Asignar privilegios base a los nuevos roles y privilegio de lectura a todos los roles
    with app.app_context():
        print('  • Asignando privilegios base a roles nuevos...')
        modulos = ['requisiciones', 'inventario', 'reportes']
        acciones = ['leer', 'crear', 'actualizar', 'eliminar']
        roles_codigos = ['SUP_MANT', 'MANT', 'SERV_GEN', 'JEFE_COMPRAS', 'CXP']
        for rol_codigo in roles_codigos:
            rol = Rol.query.filter_by(codigo=rol_codigo).first()
            if rol:
                for modulo in modulos:
                    for accion in acciones:
                        existe = RolPrivilegio.query.filter_by(rol_id=rol.id, modulo=modulo, accion=accion).first()
                        if not existe:
                            priv = RolPrivilegio(rol_id=rol.id, modulo=modulo, accion=accion, permitido=True)
                            db.session.add(priv)
        db.session.commit()
        print('    ✓ Privilegios base asignados a roles SUP_MANT y MANT')

        # Asignar privilegio de lectura de requisiciones a todos los roles
        print("  • Asignando privilegio de lectura de requisiciones a todos los roles...")
        from src.models.usuarios import Rol, RolPrivilegio
        for rol in Rol.query.all():
            existe = RolPrivilegio.query.filter_by(rol_id=rol.id, modulo='requisiciones', accion='leer').first()
            if not existe:
                priv = RolPrivilegio(rol_id=rol.id, modulo='requisiciones', accion='leer', permitido=True)
                db.session.add(priv)
        db.session.commit()
        print('    ✓ Privilegios de lectura de requisiciones asignados a todos los roles')
