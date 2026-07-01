#!/usr/bin/env python3
"""
Script de diagnóstico: Verifica el estado actual de la base de datos
sin realizar cambios

Uso:
    python database/data/diagnosticar_datos.py

Muestra:
- Cantidad de cada tipo de dato
- Detalles de productos ART encontrados
- Comparación con objetivos esperados
- Archivos Excel disponibles para importar
"""

import sys
from pathlib import Path
from tabulate import tabulate

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app import create_app
from src.models.usuarios import Usuario
from src.models.inventario import Producto
from src.models.compras import Proveedor
from src.models.requisiciones import Requisicion


def diagnosticar_base_datos():
    """Analiza el estado de la base de datos"""
    app = create_app()
    app.app_context().push()
    
    print("\n" + "="*70)
    print("DIAGNÓSTICO DE BASE DE DATOS")
    print("="*70)
    
    # Contar totales
    usuarios_total = Usuario.query.count()
    productos_total = Producto.query.count()
    proveedores_total = Proveedor.query.count()
    requisiciones_total = Requisicion.query.count()
    
    # Análisis de productos
    productos_art = Producto.query.filter(Producto.sku.like('ART%')).all()
    productos_prod = Producto.query.filter(Producto.sku.like('PROD%')).all()
    productos_otros = Producto.query.filter(
        ~Producto.sku.like('ART%'),
        ~Producto.sku.like('PROD%')
    ).all()
    
    # Comparación con objetivos
    print("\n[DATOS ACTUALES vs OBJETIVOS]\n")
    
    datos = [
        ["USUARIOS", usuarios_total, 14, "✗" if usuarios_total != 14 else "✓"],
        ["PRODUCTOS", productos_total, 74, "✗" if productos_total != 74 else "✓"],
        ["PROVEEDORES", proveedores_total, 4, "✗" if proveedores_total != 4 else "✓"],
        ["REQUISICIONES", requisiciones_total, 1, "✗" if requisiciones_total != 1 else "✓"],
    ]
    
    print(tabulate(
        datos,
        headers=["ENTIDAD", "ACTUAL", "ESPERADO", "ESTADO"],
        tablefmt="grid"
    ))
    
    # Detalle de productos
    print("\n[DESGLOSE DE PRODUCTOS]\n")
    
    productos_datos = [
        ["Productos ART (prueba)", len(productos_art), "⚠ DEBEN ELIMINARSE"],
        ["Productos PROD (Excel)", len(productos_prod), "✓ Correcto"],
        ["Otros productos", len(productos_otros), f"? ({', '.join([p.sku for p in productos_otros[:3]])})"],
    ]
    
    print(tabulate(
        productos_datos,
        headers=["TIPO", "CANTIDAD", "ESTADO"],
        tablefmt="grid"
    ))
    
    # Productos ART encontrados
    if productos_art:
        print(f"\n[PRODUCTOS ART ENCONTRADOS] ({len(productos_art)})\n")
        print("Estos deben ser eliminados:")
        for prod in productos_art:
            print(f"  - {prod.sku}: {prod.nombre}")
    
    # Verificar usuarios
    print(f"\n[USUARIOS] ({usuarios_total})\n")
    usuarios = Usuario.query.all()
    usuario_datos = []
    for u in usuarios:
        rol = "Admin" if u.rol_id == 1 else "Usuario"
        usuario_datos.append([u.codigo, u.nombre[:20], u.email[:25], rol])
    
    if usuario_datos:
        print(tabulate(
            usuario_datos[:10],
            headers=["CÓDIGO", "NOMBRE", "EMAIL", "ROL"],
            tablefmt="simple"
        ))
        if len(usuario_datos) > 10:
            print(f"  ... y {len(usuario_datos) - 10} más")
    
    # Verificar archivos Excel
    print(f"\n[ARCHIVOS EXCEL DISPONIBLES]\n")
    
    archivos_esperados = [
        ("USUARIOS_INICIALES.xlsx", "Usuarios para importar"),
        ("INVENTARIO_INICIAL.xlsx", "Productos para importar"),
        ("PROVEEDORES_INICIALES.xlsx", "Proveedores para importar"),
        ("Formato_Requisicion_REQ251027-001.xlsx", "Requisiciones para importar"),
    ]
    
    proyecto_root = Path(__file__).parent.parent.parent
    archivos_datos = []
    
    for archivo, descripcion in archivos_esperados:
        ruta = proyecto_root / archivo
        estado = "✓ Encontrado" if ruta.exists() else "✗ No encontrado"
        tamaño = f"{ruta.stat().st_size / 1024:.1f} KB" if ruta.exists() else "—"
        archivos_datos.append([archivo, descripcion, estado, tamaño])
    
    print(tabulate(
        archivos_datos,
        headers=["ARCHIVO", "DESCRIPCIÓN", "ESTADO", "TAMAÑO"],
        tablefmt="grid"
    ))
    
    # Recomendaciones
    print(f"\n[RECOMENDACIONES]\n")
    
    problemas = []
    
    if len(productos_art) > 0:
        problemas.append("✗ Hay productos ART que deben eliminarse")
    
    if usuarios_total != 14:
        problemas.append(f"✗ Hay {usuarios_total} usuarios en lugar de 14")
    
    if productos_total != 74:
        problemas.append(f"✗ Hay {productos_total} productos en lugar de 74")
    
    if proveedores_total != 4:
        problemas.append(f"✗ Hay {proveedores_total} proveedores en lugar de 4")
    
    if requisiciones_total != 1:
        problemas.append(f"✗ Hay {requisiciones_total} requisiciones en lugar de 1")
    
    if problemas:
        print("PROBLEMAS DETECTADOS:")
        for problema in problemas:
            print(f"  {problema}")
        
        print("\nSOLUCIÓN RECOMENDADA:")
        print("  1. Ejecuta: python database/data/importar_datos_limpios.py")
        print("  2. Este script eliminará ART e importará SOLO los datos reales")
        print("  3. Luego ejecuta de nuevo este diagnóstico para verificar")
    else:
        print("✓ ¡BASE DE DATOS CORRECTA!")
        print("  Todos los datos están como se esperaba.")
    
    # Estadísticas de inventario
    print(f"\n[ESTADÍSTICAS DE INVENTARIO]\n")
    
    stock_total = sum(p.stock_actual for p in Producto.query.all())
    valor_total = sum(p.stock_actual * p.costo_unitario for p in Producto.query.all())
    
    print(f"  Stock total: {stock_total:,} unidades")
    print(f"  Valor inventario: ${valor_total:,.2f}")
    
    print("\n" + "="*70)


if __name__ == '__main__':
    try:
        diagnosticar_base_datos()
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
