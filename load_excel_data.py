#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cargar datos reales desde archivos Excel en la BD
Carga: Usuarios, Productos, Inventario, Proveedores
"""

import openpyxl
from app import app, db
from src.models import (
    Rol,
    Usuario,
    Area,
    Turno,
    Marca,
    CategoriaProducto,
    UnidadMedida,
    Producto,
    Proveedor,
)
from werkzeug.security import generate_password_hash
from datetime import datetime


def load_usuarios():
    """Carga usuarios desde USUARIOS_INICIALES.xlsx"""
    print("\n[*] Cargando Usuarios...")

    wb = openpyxl.load_workbook("datos_iniciales/USUARIOS_INICIALES.xlsx")
    ws = wb.active

    usuarios_creados = 0

    # Saltamos el encabezado
    for row in ws.iter_rows(min_row=2, values_only=False):
        nombre = row[0].value
        email = row[1].value
        username = row[2].value
        password = row[3].value
        rol_nombre = row[4].value
        area_nombre = row[5].value
        turno_nombre = row[6].value
        telefono = row[7].value

        if not nombre or not username:
            continue

        # Validar que no exista
        usuario_existente = Usuario.query.filter_by(username=username).first()
        if usuario_existente:
            print(f"  [!] Usuario {username} ya existe, saltando")
            continue

        # Obtener referencias
        rol = Rol.query.filter_by(nombre=rol_nombre).first()
        if not rol:
            # Crear rol si no existe
            rol = Rol(
                codigo=rol_nombre.upper().replace(" ", "_"),
                nombre=rol_nombre,
                descripcion=f"Rol de {rol_nombre}",
                nivel_jerarquia=3,
            )
            db.session.add(rol)
            db.session.flush()

        area = Area.query.filter_by(nombre=area_nombre).first()
        if not area:
            area = Area(nombre=area_nombre, descripcion=f"Area de {area_nombre}")
            db.session.add(area)
            db.session.flush()

        turno = Turno.query.filter_by(nombre=turno_nombre).first()
        if not turno:
            # Crear turno por defecto
            turno = Turno(nombre=turno_nombre, hora_inicio="08:00", hora_fin="16:00")
            db.session.add(turno)
            db.session.flush()

        # Crear usuario
        nuevo_usuario = Usuario(
            codigo=f"USR-{username.upper()}",
            nombre=nombre,
            email=email,
            telefono=telefono,
            username=username,
            password_hash=generate_password_hash(password),
            rol_id=rol.id,
            area_id=area.id,
            turno_id=turno.id,
            activo=True,
        )

        db.session.add(nuevo_usuario)
        usuarios_creados += 1
        print(f"  [+] Usuario creado: {username} ({nombre})")

    db.session.commit()
    print(f"[OK] {usuarios_creados} usuarios cargados")


def load_productos():
    """Carga productos desde INVENTARIO_INICIAL.xlsx"""
    print("\n[*] Cargando Productos...")

    wb = openpyxl.load_workbook("datos_iniciales/INVENTARIO_INICIAL.xlsx")
    ws = wb["Inventario Inicial"]

    productos_creados = 0

    for row in ws.iter_rows(min_row=2, values_only=False):
        sku = row[0].value
        nombre = row[1].value
        descripcion = row[2].value
        categoria_nombre = row[3].value
        marca_nombre = row[4].value
        unidad_nombre = row[5].value
        stock_inicial = row[6].value or 0
        stock_minimo = row[7].value or 0
        stock_maximo = row[8].value or 0
        costo_unitario = row[9].value or 0

        if not sku or not nombre:
            continue

        # Validar que no exista
        producto_existente = Producto.query.filter_by(sku=sku).first()
        if producto_existente:
            print(f"  [!] Producto {sku} ya existe, saltando")
            continue

        # Obtener/crear categoría
        categoria = CategoriaProducto.query.filter_by(nombre=categoria_nombre).first()
        if not categoria:
            categoria = CategoriaProducto(
                nombre=categoria_nombre,
                descripcion=f"Categoria: {categoria_nombre}",
                activo=True,
            )
            db.session.add(categoria)
            db.session.flush()

        # Obtener/crear marca
        marca = Marca.query.filter_by(nombre=marca_nombre).first()
        if not marca:
            marca = Marca(
                nombre=marca_nombre, descripcion=f"Marca: {marca_nombre}", activo=True
            )
            db.session.add(marca)
            db.session.flush()

        # Obtener/crear unidad
        unidad = UnidadMedida.query.filter_by(nombre=unidad_nombre).first()
        if not unidad:
            unidad = UnidadMedida(
                nombre=unidad_nombre,
                codigo=unidad_nombre[:3].upper(),
                descripcion=f"Unidad: {unidad_nombre}",
                activo=True,
            )
            db.session.add(unidad)
            db.session.flush()

        # Crear producto
        nuevo_producto = Producto(
            sku=sku,
            nombre=nombre,
            descripcion=descripcion,
            marca_id=marca.id,
            categoria_id=categoria.id,
            unidad_medida_id=unidad.id,
            stock_actual=int(stock_inicial) if stock_inicial else 0,
            stock_minimo=int(stock_minimo) if stock_minimo else 0,
            stock_maximo=int(stock_maximo) if stock_maximo else 0,
            costo_unitario=float(costo_unitario) if costo_unitario else 0,
            costo_promedio=float(costo_unitario) if costo_unitario else 0,
            activo=True,
        )

        db.session.add(nuevo_producto)
        productos_creados += 1
        print(f"  [+] Producto: {sku} - {nombre}")

    db.session.commit()
    print(f"[OK] {productos_creados} productos cargados")


def load_proveedores():
    """Carga proveedores desde PROVEEDORES_INICIALES.xlsx"""
    print("\n[*] Cargando Proveedores...")

    wb = openpyxl.load_workbook("datos_iniciales/PROVEEDORES_INICIALES.xlsx")
    ws = wb.active

    proveedores_creados = 0

    for row in ws.iter_rows(min_row=2, values_only=False):
        codigo = row[0].value
        nombre = row[1].value
        contacto = row[2].value
        email = row[3].value
        telefono = row[4].value

        if not codigo or not nombre:
            continue

        # Validar que no exista
        proveedor_existente = Proveedor.query.filter_by(codigo=codigo).first()
        if proveedor_existente:
            print(f"  [!] Proveedor {codigo} ya existe, saltando")
            continue

        # Crear proveedor
        nuevo_proveedor = Proveedor(
            codigo=codigo,
            nombre=nombre,
            contacto=contacto,
            email=email,
            telefono=telefono,
            activo=True,
        )

        db.session.add(nuevo_proveedor)
        proveedores_creados += 1
        print(f"  [+] Proveedor: {codigo} - {nombre}")

    db.session.commit()
    print(f"[OK] {proveedores_creados} proveedores cargados")


def main():
    """Función principal"""
    with app.app_context():
        print("[*] Cargando datos desde Excel...")
        print("=" * 60)

        try:
            load_usuarios()
            load_productos()
            load_proveedores()

            print("\n" + "=" * 60)
            print("[OK] Completo - Todos los datos cargados exitosamente")

        except Exception as e:
            print(f"\n[ERROR] Error al cargar datos: {e}")
            import traceback

            traceback.print_exc()
            db.session.rollback()


if __name__ == "__main__":
    main()
