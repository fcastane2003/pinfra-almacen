#!/usr/bin/env python3
"""Script para cargar datos reales de producción"""

from app import app, db
from src.models.usuarios import Usuario, Rol, Area, Turno
from src.models.compras import (
    Proveedor,
    OrdenCompra,
    OrdenCompraDetalle,
    Factura,
    FacturaDetalle,
)
from src.models.inventario import Producto, Marca, CategoriaProducto, UnidadMedida
from src.models.requisiciones import Requisicion, RequisicionDetalle, RequisicionEstado
from datetime import datetime, timedelta
import random


def generar_usuarios():
    """Generar 15 usuarios con diferentes roles"""
    usuarios_datos = [
        {
            "nombre": "Carlos González",
            "email": "carlos.gonzalez@empresa.cl",
            "username": "cgonzalez",
            "rol": "ADMIN",
        },
        {
            "nombre": "María Rodríguez",
            "email": "maria.rodriguez@empresa.cl",
            "username": "mrodriguez",
            "rol": "COORD",
        },
        {
            "nombre": "Juan Pérez",
            "email": "juan.perez@empresa.cl",
            "username": "jperez",
            "rol": "ALMAC",
        },
        {
            "nombre": "Ana López",
            "email": "ana.lopez@empresa.cl",
            "username": "alopez",
            "rol": "USER",
        },
        {
            "nombre": "Roberto Silva",
            "email": "roberto.silva@empresa.cl",
            "username": "rsilva",
            "rol": "USER",
        },
        {
            "nombre": "Patricia Torres",
            "email": "patricia.torres@empresa.cl",
            "username": "ptorres",
            "rol": "ALMAC",
        },
        {
            "nombre": "Miguel Fernández",
            "email": "miguel.fernandez@empresa.cl",
            "username": "mfernandez",
            "rol": "USER",
        },
        {
            "nombre": "Carmen Martínez",
            "email": "carmen.martinez@empresa.cl",
            "username": "cmartinez",
            "rol": "COORD",
        },
        {
            "nombre": "Luis Gutiérrez",
            "email": "luis.gutierrez@empresa.cl",
            "username": "lgutierrez",
            "rol": "USER",
        },
        {
            "nombre": "Sandra Díaz",
            "email": "sandra.diaz@empresa.cl",
            "username": "sdiaz",
            "rol": "ALMAC",
        },
        {
            "nombre": "Fernando Rivas",
            "email": "fernando.rivas@empresa.cl",
            "username": "frivas",
            "rol": "USER",
        },
        {
            "nombre": "Claudio Rojas",
            "email": "claudio.rojas@empresa.cl",
            "username": "crojas",
            "rol": "USER",
        },
        {
            "nombre": "Francisca Herrera",
            "email": "francisca.herrera@empresa.cl",
            "username": "fherrera",
            "rol": "COORD",
        },
        {
            "nombre": "Javier Morales",
            "email": "javier.morales@empresa.cl",
            "username": "jmorales",
            "rol": "USER",
        },
        {
            "nombre": "Verónica Castillo",
            "email": "veronica.castillo@empresa.cl",
            "username": "vcastillo",
            "rol": "ALMAC",
        },
    ]

    usuarios_creados = []
    turno_mat = Turno.query.filter_by(nombre="Matutino").first()
    area_servicios = Area.query.filter_by(nombre="Servicios Generales").first()

    for datos in usuarios_datos:
        rol = Rol.query.filter_by(codigo=datos["rol"]).first()

        usuario = Usuario.query.filter_by(username=datos["username"]).first()
        if not usuario:
            usuario = Usuario(
                codigo=f"USU-{datos['username'].upper()}",
                nombre=datos["nombre"],
                email=datos["email"],
                username=datos["username"],
                rol_id=rol.id,
                turno_id=turno_mat.id if turno_mat else None,
                area_id=area_servicios.id if area_servicios else None,
            )
            usuario.set_password("password123")
            db.session.add(usuario)
            usuarios_creados.append(usuario)

    db.session.commit()
    return usuarios_creados


def generar_marcas():
    """Generar más marcas"""
    marcas = [
        "Kimberly-Clark",
        "Henkel",
        "SC Johnson",
        "Bosch",
        "Stanley",
        "3M",
        "Shell",
        "Xerox",
        "Bic",
        "Lombard",
        "Colgate",
        "Procter",
        "Unilever",
        "Reckitt",
        "Clorox",
        "Ecolab",
        "Seventh Generation",
    ]

    marcas_creadas = []
    for nombre in marcas:
        marca = Marca.query.filter_by(nombre=nombre).first()
        if not marca:
            marca = Marca(nombre=nombre)
            db.session.add(marca)
            marcas_creadas.append(marca)

    db.session.commit()
    return marcas_creadas


def generar_proveedores():
    """Generar 12 proveedores"""
    proveedores_datos = [
        {
            "codigo": "PROV-001",
            "nombre": "Distribuidor Nacional S.A.",
            "contacto": "Carlos Mendoza",
            "telefono": "2-22456789",
            "email": "ventas@distrib.cl",
        },
        {
            "codigo": "PROV-002",
            "nombre": "Importadora del Pacífico",
            "contacto": "María López",
            "telefono": "2-28765432",
            "email": "contacto@importadora.cl",
        },
        {
            "codigo": "PROV-003",
            "nombre": "Químicos Industriales S.A.",
            "contacto": "Jorge Silva",
            "telefono": "41-2456789",
            "email": "ventas@quimicos.cl",
        },
        {
            "codigo": "PROV-004",
            "nombre": "Proveedora Centro Sur",
            "contacto": "Patricia González",
            "telefono": "45-9876543",
            "email": "info@centrosur.cl",
        },
        {
            "codigo": "PROV-005",
            "nombre": "Suplidora de Región",
            "contacto": "Ricardo Rojas",
            "telefono": "51-4563210",
            "email": "ventas@suplidora.cl",
        },
        {
            "codigo": "PROV-006",
            "nombre": "Matriz de Distribución",
            "contacto": "Sandra Díaz",
            "telefono": "2-29876543",
            "email": "pedidos@matriz.cl",
        },
        {
            "codigo": "PROV-007",
            "nombre": "Comercial Metropolitana",
            "contacto": "Fernando Rivas",
            "telefono": "2-22234567",
            "email": "venta@comercial.cl",
        },
        {
            "codigo": "PROV-008",
            "nombre": "Distribuidora Zonal",
            "contacto": "Francisca Herrera",
            "telefono": "32-5432109",
            "email": "info@zonal.cl",
        },
        {
            "codigo": "PROV-009",
            "nombre": "Logística de Productos",
            "contacto": "Javier Morales",
            "telefono": "2-24567890",
            "email": "logistica@logit.cl",
        },
        {
            "codigo": "PROV-010",
            "nombre": "Proveeduría Industrial",
            "contacto": "Verónica Castillo",
            "telefono": "35-8765432",
            "email": "pedidos@industrial.cl",
        },
        {
            "codigo": "PROV-011",
            "nombre": "Mayorista General",
            "contacto": "Luis Gutiérrez",
            "telefono": "2-26789012",
            "email": "ventas@mayorista.cl",
        },
        {
            "codigo": "PROV-012",
            "nombre": "Distribuidor Premium",
            "contacto": "Claudio Rojas",
            "telefono": "2-27890123",
            "email": "premium@distribuidor.cl",
        },
    ]

    proveedores_creados = []
    for datos in proveedores_datos:
        proveedor = Proveedor.query.filter_by(codigo=datos["codigo"]).first()
        if not proveedor:
            proveedor = Proveedor(
                codigo=datos["codigo"],
                nombre=datos["nombre"],
                contacto=datos["contacto"],
                telefono=datos["telefono"],
                email=datos["email"],
                dias_entrega=random.randint(3, 10),
            )
            db.session.add(proveedor)
            proveedores_creados.append(proveedor)

    db.session.commit()
    return proveedores_creados


def generar_productos():
    """Generar 104 productos"""
    productos_info = [
        # Categoría Limpieza (25 productos)
        (
            "LIMP-001",
            "Detergente Líquido Concentrado 5L",
            "Limpieza",
            "SC Johnson",
            12.5,
            100,
            150,
        ),
        (
            "LIMP-002",
            "Desinfectante Multipropósito 1L",
            "Limpieza",
            "SC Johnson",
            3.5,
            150,
            200,
        ),
        ("LIMP-003", "Alcohol Etílico 96° 1L", "Limpieza", "Ecolab", 5.2, 80, 120),
        ("LIMP-004", "Cloro Activado 1L", "Limpieza", "Clorox", 2.1, 200, 300),
        (
            "LIMP-005",
            "Limpiador Cristales 500ml",
            "Limpieza",
            "SC Johnson",
            4.0,
            75,
            100,
        ),
        ("LIMP-006", "Jabón Polvo 1kg", "Limpieza", "Colgate", 6.5, 50, 80),
        ("LIMP-007", "Desengrasante Industrial 5L", "Limpieza", "Henkel", 15.0, 40, 60),
        ("LIMP-008", "Lejía Concentrada 1L", "Limpieza", "Clorox", 2.8, 150, 200),
        ("LIMP-009", "Limpiador Pisos 5L", "Limpieza", "SC Johnson", 8.5, 60, 100),
        ("LIMP-010", "Shampoo Industrial 10L", "Limpieza", "Henkel", 22.0, 30, 50),
        ("LIMP-011", "Detergente Enzimático 1kg", "Limpieza", "Ecolab", 14.0, 45, 70),
        (
            "LIMP-012",
            "Desodorante de Ambiente 400ml",
            "Limpieza",
            "SC Johnson",
            5.5,
            100,
            150,
        ),
        ("LIMP-013", "Antimoho 500ml", "Limpieza", "Henkel", 7.2, 60, 90),
        ("LIMP-014", "Limpiador Ácido 1L", "Limpieza", "Ecolab", 3.8, 120, 180),
        ("LIMP-015", "Cera para Pisos 1L", "Limpieza", "SC Johnson", 9.5, 40, 60),
        ("LIMP-016", "Detergente Ropa 1kg", "Limpieza", "Colgate", 5.0, 80, 120),
        ("LIMP-017", "Suavizante Textil 5L", "Limpieza", "Unilever", 8.0, 50, 80),
        ("LIMP-018", "Blanqueador Óptico 500ml", "Limpieza", "Reckitt", 6.8, 70, 100),
        (
            "LIMP-019",
            "Limpiador de Baño 750ml",
            "Limpieza",
            "SC Johnson",
            3.2,
            180,
            250,
        ),
        ("LIMP-020", "Abrillantador 500ml", "Limpieza", "Henkel", 8.5, 55, 85),
        ("LIMP-021", "Desinfectante Spray 600ml", "Limpieza", "Ecolab", 4.5, 100, 150),
        (
            "LIMP-022",
            "Limpiador Multiusos Concentrado",
            "Limpieza",
            "SC Johnson",
            11.0,
            45,
            70,
        ),
        ("LIMP-023", "Removedor de Manchas 500ml", "Limpieza", "Henkel", 5.5, 90, 130),
        ("LIMP-024", "Aire Fresco Spray 300ml", "Limpieza", "Ecolab", 3.8, 150, 200),
        (
            "LIMP-025",
            "Deshollinador Químico 1kg",
            "Limpieza",
            "Seventh Generation",
            12.5,
            35,
            55,
        ),
        # Categoría Mantenimiento (25 productos)
        (
            "MANT-001",
            "Aceite Hidráulico ISO 32 - 5L",
            "Mantenimiento",
            "Shell",
            35.5,
            30,
            50,
        ),
        (
            "MANT-002",
            "Grasa Multipropósito 500g",
            "Mantenimiento",
            "Shell",
            8.5,
            100,
            150,
        ),
        ("MANT-003", "Lubricante de Cadena 1L", "Mantenimiento", "3M", 12.0, 60, 90),
        (
            "MANT-004",
            "Sellante Silicona 300ml",
            "Mantenimiento",
            "Henkel",
            4.5,
            120,
            180,
        ),
        ("MANT-005", "Pasta de Teflón 500g", "Mantenimiento", "3M", 9.2, 50, 80),
        ("MANT-006", "Tinta Roja Líquida 1L", "Mantenimiento", "Ecolab", 15.0, 40, 60),
        ("MANT-007", "Espuma Antiespumante 1L", "Mantenimiento", "Shell", 18.5, 35, 55),
        (
            "MANT-008",
            "Preservante de Madera 1L",
            "Mantenimiento",
            "Henkel",
            22.0,
            25,
            40,
        ),
        (
            "MANT-009",
            "Limpiador de Carbones 500ml",
            "Mantenimiento",
            "3M",
            8.0,
            70,
            100,
        ),
        (
            "MANT-010",
            "Removedor Óxido Spray 600ml",
            "Mantenimiento",
            "3M",
            6.5,
            110,
            160,
        ),
        ("MANT-011", "Protector Metal 400ml", "Mantenimiento", "Shell", 7.8, 95, 140),
        (
            "MANT-012",
            "Limpiador Contaminantes 1L",
            "Mantenimiento",
            "Ecolab",
            14.5,
            45,
            70,
        ),
        (
            "MANT-013",
            "Corrosivo Industrial 1kg",
            "Mantenimiento",
            "Henkel",
            25.0,
            20,
            35,
        ),
        ("MANT-014", "Soldadura Plata 100g", "Mantenimiento", "Bosch", 45.0, 15, 25),
        ("MANT-015", "Flexol Adaptador 500ml", "Mantenimiento", "3M", 10.5, 60, 90),
        (
            "MANT-016",
            "Anticorrosivo Pintura 500ml",
            "Mantenimiento",
            "Henkel",
            8.5,
            85,
            130,
        ),
        ("MANT-017", "Limpiador Inyectores 1L", "Mantenimiento", "Shell", 11.0, 50, 75),
        ("MANT-018", "Filtro Magnético 1kg", "Mantenimiento", "3M", 6.0, 100, 150),
        ("MANT-019", "Solvente Industrial 1L", "Mantenimiento", "Ecolab", 9.5, 70, 110),
        (
            "MANT-020",
            "Lubricante Extrema Presión 1L",
            "Mantenimiento",
            "Shell",
            16.5,
            45,
            70,
        ),
        ("MANT-021", "Antiadherente PTFE 500ml", "Mantenimiento", "3M", 13.0, 40, 65),
        (
            "MANT-022",
            "Inhibidor Corrosión Vapor 1kg",
            "Mantenimiento",
            "Henkel",
            19.5,
            30,
            50,
        ),
        ("MANT-023", "Limpiador Turbo 500ml", "Mantenimiento", "Shell", 10.0, 60, 90),
        ("MANT-024", "Nylon PA66 1kg", "Mantenimiento", "Bosch", 28.0, 18, 30),
        (
            "MANT-025",
            "Refrigerante Concentrado 1L",
            "Mantenimiento",
            "Ecolab",
            12.5,
            55,
            85,
        ),
        # Categoría Oficina (27 productos)
        ("OFIC-001", "Papel Bond A4 500 hojas", "Oficina", "Xerox", 3.5, 200, 300),
        ("OFIC-002", "Tóner Negro Laserjet", "Oficina", "Xerox", 45.0, 25, 40),
        ("OFIC-003", "Cartuchos Tinta Color (set)", "Oficina", "Bic", 25.5, 40, 60),
        ("OFIC-004", "Bolígrafos Azul (caja 50)", "Oficina", "Bic", 5.0, 150, 200),
        ("OFIC-005", "Carpetas Plástico Oficio", "Oficina", "Lombard", 2.0, 300, 400),
        ("OFIC-006", "Ganchos Metálicos No.6", "Oficina", "Stanley", 1.5, 500, 700),
        ("OFIC-007", "Pegamento Barra 15g", "Oficina", "Henkel", 1.2, 400, 550),
        ("OFIC-008", "Lápiz Grafito HB (caja 12)", "Oficina", "Bic", 2.5, 200, 300),
        ("OFIC-009", "Corrector Líquido 20ml", "Oficina", "Bic", 1.8, 250, 350),
        (
            "OFIC-010",
            "Marcadores Permanentes (caja 12)",
            "Oficina",
            "Bic",
            6.5,
            100,
            150,
        ),
        ("OFIC-011", "Cinta Adhesiva 48mm", "Oficina", "3M", 2.2, 350, 500),
        ("OFIC-012", "Post-it Amarillo 100 hojas", "Oficina", "3M", 3.0, 200, 300),
        (
            "OFIC-013",
            "Cuadernos Anillados 100 hojas",
            "Oficina",
            "Lombard",
            4.5,
            120,
            180,
        ),
        ("OFIC-014", "Separadores Índice", "Oficina", "Stanley", 2.5, 250, 350),
        ("OFIC-015", "Clips Mariposa No.50", "Oficina", "Stanley", 1.0, 600, 800),
        ("OFIC-016", "Engrapadora Metálica", "Oficina", "Stanley", 8.0, 50, 80),
        ("OFIC-017", "Grapas 26/6 (caja 1000)", "Oficina", "Stanley", 1.5, 400, 600),
        ("OFIC-018", "Perforador Doble Orificio", "Oficina", "Stanley", 6.5, 60, 90),
        ("OFIC-019", "Tijera Escolar 20cm", "Oficina", "Stanley", 3.5, 150, 200),
        ("OFIC-020", "Regla Metálica 30cm", "Oficina", "Stanley", 2.0, 200, 300),
        ("OFIC-021", "Portaminas Mecánico 0.7mm", "Oficina", "Bic", 3.0, 180, 250),
        ("OFIC-022", "Borrador Escolar (caja 20)", "Oficina", "Bic", 2.5, 220, 320),
        (
            "OFIC-023",
            "Papel Mantequilla A4 500 hojas",
            "Oficina",
            "Xerox",
            5.5,
            100,
            150,
        ),
        (
            "OFIC-024",
            "Sobres Oficio (paquete 100)",
            "Oficina",
            "Lombard",
            3.5,
            180,
            250,
        ),
        (
            "OFIC-025",
            "Fólder Clasificador (set 4)",
            "Oficina",
            "Lombard",
            4.0,
            150,
            200,
        ),
        ("OFIC-026", "Pizarra Blanca 60x40cm", "Oficina", "3M", 12.0, 30, 50),
        ("OFIC-027", "Tiza Blanca (caja 12)", "Oficina", "Bic", 1.5, 400, 550),
        # Categoría Seguridad (15 productos)
        (
            "SEGU-001",
            "Chaleco Reflectante Naranja",
            "Seguridad",
            "Stanley",
            8.5,
            100,
            150,
        ),
        ("SEGU-002", "Casco Blanco Industrial", "Seguridad", "Bosch", 12.0, 80, 120),
        (
            "SEGU-003",
            "Guantes Látex Nitrilo (caja 100)",
            "Seguridad",
            "3M",
            6.5,
            200,
            300,
        ),
        ("SEGU-004", "Mascarilla N95 (caja 50)", "Seguridad", "3M", 15.0, 150, 200),
        ("SEGU-005", "Gafas de Seguridad", "Seguridad", "Stanley", 7.5, 120, 180),
        ("SEGU-006", "Botas Punta de Acero", "Seguridad", "Stanley", 35.0, 40, 60),
        ("SEGU-007", "Cinturón de Seguridad", "Seguridad", "Bosch", 25.0, 35, 50),
        ("SEGU-008", "Señalética Piso Mojado", "Seguridad", "Stanley", 3.5, 200, 300),
        ("SEGU-009", "Cinta Demarcadora 50mm", "Seguridad", "3M", 4.0, 180, 250),
        ("SEGU-010", "Letrero Prohibido Fumar", "Seguridad", "Stanley", 2.0, 300, 400),
        ("SEGU-011", "Linterna Emergencia LED", "Seguridad", "Bosch", 18.0, 50, 75),
        ("SEGU-012", "Botiquín Primeros Auxilios", "Seguridad", "3M", 22.0, 30, 45),
        ("SEGU-013", "Extintor Polvo 1kg", "Seguridad", "Bosch", 28.0, 25, 40),
        ("SEGU-014", "Señal Ruta Evacuación", "Seguridad", "Stanley", 5.5, 150, 200),
        ("SEGU-015", "Cono Reflectante 75cm", "Seguridad", "Stanley", 9.5, 100, 150),
        # Categoría Herramientas (12 productos)
        ("HERR-001", "Martillo Garra 500g", "Herramientas", "Stanley", 12.0, 60, 90),
        (
            "HERR-002",
            "Destornillador Phillips #2",
            "Herramientas",
            "Stanley",
            5.5,
            100,
            150,
        ),
        ("HERR-003", "Llave Inglesa 24mm", "Herramientas", "Stanley", 8.5, 80, 120),
        ("HERR-004", "Alicate Corte Lateral", "Herramientas", "Stanley", 7.0, 100, 150),
        (
            "HERR-005",
            "Destornillador Plano 1/4",
            "Herramientas",
            "Stanley",
            4.5,
            120,
            180,
        ),
        ("HERR-006", "Pala Cuadrada Acero", "Herramientas", "Bosch", 15.0, 50, 75),
        ("HERR-007", "Escoba Industrial", "Herramientas", "Stanley", 6.0, 150, 200),
        ("HERR-008", "Recogedor de Basura", "Herramientas", "Stanley", 4.5, 180, 250),
        ("HERR-009", "Cinta Métrica 5m", "Herramientas", "Stanley", 6.5, 120, 180),
        ("HERR-010", "Nivel Burbuja 60cm", "Herramientas", "Stanley", 14.0, 40, 60),
        (
            "HERR-011",
            "Juego Llaves Fijas (13 piezas)",
            "Herramientas",
            "Bosch",
            25.0,
            30,
            50,
        ),
        (
            "HERR-012",
            "Soplete Soldadura Portátil",
            "Herramientas",
            "Bosch",
            45.0,
            15,
            25,
        ),
    ]

    productos_creados = []
    categorias = {cat.nombre: cat for cat in CategoriaProducto.query.all()}
    marcas = {marca.nombre: marca for marca in Marca.query.all()}
    unidad_pza = UnidadMedida.query.filter_by(codigo="Pza").first()

    for sku, nombre, categoria, marca, costo, stock_min, stock_actual in productos_info:
        producto = Producto.query.filter_by(sku=sku).first()
        if not producto:
            producto = Producto(
                sku=sku,
                nombre=nombre,
                descripcion=f"Producto: {nombre}",
                categoria_id=categorias[categoria].id,
                marca_id=marcas[marca].id,
                costo_unitario=costo,
                stock_minimo=stock_min,
                stock_actual=stock_actual,
                unidad_medida_id=unidad_pza.id if unidad_pza else None,
                activo=True,
            )
            db.session.add(producto)
            productos_creados.append(producto)

    db.session.commit()
    return productos_creados


def generar_requisiciones():
    """Generar 77 requisiciones"""
    usuarios = Usuario.query.filter(
        Usuario.rol_id != Rol.query.filter_by(codigo="ADMIN").first().id
    ).all()
    productos = Producto.query.all()

    # Estados disponibles - se asignan como strings directamente
    estados_disponibles = ["PENDIENTE", "APROBADA", "RECHAZADA", "COMPLETADA"]

    fecha_base = datetime.now() - timedelta(days=180)

    for i in range(77):
        solicitante = random.choice(usuarios)
        estado = random.choices(
            ["PENDIENTE", "APROBADA", "RECHAZADA", "COMPLETADA"],
            weights=[20, 40, 10, 30],
        )[0]
        fecha = fecha_base + timedelta(days=random.randint(0, 180))

        requisicion = Requisicion(
            numero=f"REQ-{2024001 + i:06d}",
            solicitante_id=solicitante.id,
            estado=estado,
            fecha_solicitud=fecha,
            fecha_aprobacion=(
                fecha + timedelta(days=random.randint(1, 5))
                if estado in ["APROBADA", "COMPLETADA"]
                else None
            ),
            fecha_entrega=(
                fecha + timedelta(days=random.randint(5, 15))
                if estado == "COMPLETADA"
                else None
            ),
            observaciones=f"Requisición automática #{i+1}",
        )

        # 2-5 líneas por requisición
        for _ in range(random.randint(2, 5)):
            producto = random.choice(productos)
            cantidad = random.randint(5, 100)

            detalle = RequisicionDetalle(
                producto_id=producto.id,
                cantidad_solicitada=cantidad,
                cantidad_entregada=(
                    cantidad if estado == "COMPLETADA" else random.randint(0, cantidad)
                ),
                observaciones=f"Línea de requisición #{requisicion.numero}",
            )
            requisicion.detalles.append(detalle)

        db.session.add(requisicion)

    db.session.commit()
    print(f"[OK] 77 requisiciones creadas")


def generar_ordenes_compra():
    """Generar 9 órdenes de compra"""
    proveedores = Proveedor.query.all()
    productos = Producto.query.all()

    estados = {
        "PENDIENTE": "PENDIENTE",
        "CONFIRMADA": "CONFIRMADA",
        "ENTREGADA": "ENTREGADA",
        "CANCELADA": "CANCELADA",
    }

    fecha_base = datetime.now() - timedelta(days=180)

    for i in range(9):
        proveedor = random.choice(proveedores)
        estado = random.choices(
            ["PENDIENTE", "CONFIRMADA", "ENTREGADA", "CANCELADA"],
            weights=[15, 25, 50, 10],
        )[0]
        fecha = fecha_base + timedelta(days=random.randint(0, 180))

        orden = OrdenCompra(
            numero=f"OC-{2024001 + i:05d}",
            proveedor_id=proveedor.id,
            estado=estado,
            fecha_creacion=fecha,
            fecha_entrega_estimada=fecha + timedelta(days=random.randint(3, 15)),
            fecha_entrega_real=(
                fecha + timedelta(days=random.randint(3, 20))
                if estado in ["ENTREGADA"]
                else None
            ),
            monto_total=0,
            observaciones=f"Orden de compra automática #{i+1}",
        )

        # 3-8 líneas por orden
        monto_total = 0
        for _ in range(random.randint(3, 8)):
            producto = random.choice(productos)
            cantidad = random.randint(10, 200)
            precio = producto.costo_unitario * random.uniform(
                0.85, 1.15
            )  # ±15% variación
            subtotal = cantidad * precio
            monto_total += subtotal

            detalle = OrdenCompraDetalle(
                producto_id=producto.id,
                cantidad=cantidad,
                costo_unitario=precio,
            )
            orden.detalles.append(detalle)

        orden.monto_total = monto_total
        db.session.add(orden)

    db.session.commit()
    print(f"[OK] 9 órdenes de compra creadas")


def generar_facturas():
    """Generar 9 facturas"""
    proveedores = Proveedor.query.all()
    productos = Producto.query.all()

    estados = ["EMITIDA", "PAGADA", "RECHAZADA", "ANULADA"]

    fecha_base = datetime.now() - timedelta(days=180)

    for i in range(9):
        proveedor = random.choice(proveedores)
        estado = random.choices(estados, weights=[20, 60, 10, 10])[0]
        fecha = fecha_base + timedelta(days=random.randint(0, 180))

        factura = Factura(
            numero_factura=f"FAC-{2024001 + i:05d}",
            proveedor_id=proveedor.id,
            estado=estado,
            fecha_emision=fecha,
            fecha_vencimiento=fecha + timedelta(days=random.randint(15, 60)),
            fecha_pago=(
                fecha + timedelta(days=random.randint(15, 70))
                if estado == "PAGADA"
                else None
            ),
            monto_neto=0,
            monto_impuesto=0,
            monto_total=0,
            observaciones=f"Factura automática #{i+1}",
        )

        # 2-6 líneas por factura
        monto_neto = 0
        for _ in range(random.randint(2, 6)):
            producto = random.choice(productos)
            cantidad = random.randint(5, 150)
            precio = producto.costo_unitario * random.uniform(0.85, 1.15)
            subtotal = cantidad * precio
            monto_neto += subtotal

            detalle = FacturaDetalle(
                producto_id=producto.id,
                cantidad=cantidad,
                precio_unitario=precio,
                monto=subtotal,
            )
            factura.detalles.append(detalle)

        # Cálculo de impuestos (19% IVA en Chile)
        monto_impuesto = monto_neto * 0.19
        monto_total = monto_neto + monto_impuesto

        factura.monto_neto = monto_neto
        factura.monto_impuesto = monto_impuesto
        factura.monto_total = monto_total

        db.session.add(factura)

    db.session.commit()
    print(f"[OK] 9 facturas creadas")


def main():
    with app.app_context():
        try:
            print("\n[*] Iniciando carga de datos reales...\n")

            print("[-] Generando 15 usuarios...")
            generar_usuarios()
            print("[OK] 15 usuarios creados")

            print("[-] Generando marcas adicionales...")
            generar_marcas()
            print("[OK] Marcas generadas")

            print("[-] Generando 12 proveedores...")
            generar_proveedores()
            print("[OK] 12 proveedores creados")

            print("[-] Generando 104 productos...")
            generar_productos()
            print("[OK] 104 productos creados")

            print("[-] Generando 77 requisiciones...")
            generar_requisiciones()

            print("[-] Generando 9 órdenes de compra...")
            generar_ordenes_compra()

            print("[-] Generando 9 facturas...")
            generar_facturas()

            print("\n" + "=" * 80)
            print("[SUCCESS] DATOS REALES CARGADOS EXITOSAMENTE")
            print("=" * 80)
            print("\n📊 RESUMEN:")
            print(f"   • Usuarios: 15")
            print(f"   • Proveedores: 12")
            print(f"   • Productos: 104")
            print(f"   • Requisiciones: 77")
            print(f"   • Órdenes de Compra: 9")
            print(f"   • Facturas: 9")
            print("\n[SUCCESS] Sistema listo con datos reales de producción\n")

        except Exception as e:
            print(f"\n[ERROR] Error: {str(e)}")
            import traceback

            traceback.print_exc()
            db.session.rollback()


if __name__ == "__main__":
    main()
