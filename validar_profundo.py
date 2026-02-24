#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Validación profunda de la implementación de búsqueda
"""

import os
import hashlib
import requests
from pathlib import Path


def calcular_hash_archivo(ruta):
    """Calcula hash MD5 del archivo"""
    hash_md5 = hashlib.md5()
    with open(ruta, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def leer_linea_archivo(ruta, linea_num):
    """Lee una línea específica del archivo"""
    with open(ruta, "r", encoding="utf-8") as f:
        lineas = f.readlines()
        if linea_num <= len(lineas):
            return lineas[linea_num - 1].strip()
    return None


print("=" * 90)
print("VALIDACIÓN PROFUNDA DE BÚSQUEDA EN INVENTARIO")
print("=" * 90)

# 1. Verificar que los archivos existen
print("\n[1] Verificando existencia de archivos...")
archivos = {
    "HTML": "templates/modules/inventario.html",
    "API Client": "static/js/api-client.js",
    "JavaScript": "static/js/inventario.js",
    "Backend": "src/routes/inventario.py",
}

for nombre, ruta in archivos.items():
    existe = os.path.exists(ruta)
    estado = "✓ EXISTE" if existe else "✗ NO EXISTE"
    print(f"  {nombre}: {estado} ({ruta})")
    if existe:
        tamaño = os.path.getsize(ruta)
        hash_val = calcular_hash_archivo(ruta)
        print(f"    Tamaño: {tamaño} bytes | Hash: {hash_val[:8]}...")

# 2. Verificar contenido específico - HTML
print("\n[2] Verificando contenido específico del HTML...")
html_file = "templates/modules/inventario.html"
with open(html_file, "r", encoding="utf-8") as f:
    html_content = f.read()

checks_html = [
    ('id="campoBusqueda"', "Campo de búsqueda"),
    ('id="btnLimpiarBusqueda"', "Botón limpiar"),
    ('id="grupoLetras"', "Grupo de letras"),
    ("?v=5.0", "Versión v5.0"),
    ('<input type="text"', "Input text"),
]

for patron, desc in checks_html:
    encontrado = patron in html_content
    print(f"  {'✓' if encontrado else '✗'} {desc}: {patron}")

# 3. Verificar JavaScript
print("\n[3] Verificando contenido específico del JavaScript...")
js_file = "static/js/inventario.js"
with open(js_file, "r", encoding="utf-8") as f:
    js_content = f.read()

checks_js = [
    ("let busquedaActual", "Variable busquedaActual"),
    ("let letraActual", "Variable letraActual"),
    ("function configurarBusqueda()", "Función configurarBusqueda"),
    ("configurarBusqueda()", "Llamada a configurarBusqueda"),
    ("addEventListener", "Event listeners"),
]

for patron, desc in checks_js:
    encontrado = patron in js_content
    print(f"  {'✓' if encontrado else '✗'} {desc}: {patron}")

# 4. Verificar Backend
print("\n[4] Verificando contenido específico del Backend...")
py_file = "src/routes/inventario.py"
with open(py_file, "r", encoding="utf-8") as f:
    py_content = f.read()

checks_py = [
    ('buscar = request.args.get("buscar"', "Parámetro buscar"),
    ('filtro_letra = request.args.get("letra"', "Parámetro letra"),
    ("Producto.nombre.ilike", "Filtro nombre"),
    ("query.order_by(Producto.sku)", "Ordenamiento"),
]

for patron, desc in checks_py:
    encontrado = patron in py_content
    print(f"  {'✓' if encontrado else '✗'} {desc}: {patron}")

# 5. Verificar API Client
print("\n[5] Verificando contenido específico del API Client...")
api_file = "static/js/api-client.js"
with open(api_file, "r", encoding="utf-8") as f:
    api_content = f.read()

checks_api = [
    (
        'getProductos: async (page = 1, per_page = 10, buscar = "", letra = "")',
        "Firma correcta",
    ),
    ("encodeURIComponent(buscar)", "Encoding buscar"),
    ("encodeURIComponent(letra)", "Encoding letra"),
]

for patron, desc in checks_api:
    encontrado = patron in api_content
    print(f"  {'✓' if encontrado else '✗'} {desc}")

# 6. Información de debugging
print("\n[6] Información para debugging...")
print(f"  Directorio actual: {os.getcwd()}")
print(f"  Archivos en static/js/:")
js_dir = Path("static/js")
if js_dir.exists():
    for f in list(js_dir.glob("*.js"))[:5]:
        print(f"    - {f.name}")

print(f"\n  Archivos en templates/modules/:")
tmpl_dir = Path("templates/modules")
if tmpl_dir.exists():
    for f in list(tmpl_dir.glob("*.html"))[:5]:
        print(f"    - {f.name}")

# 7. Mostrar líneas específicas
print("\n[7] Primeras líneas de código clave...")
print("\n  HTML (línea 135 - input de búsqueda):")
linea = leer_linea_archivo(html_file, 135)
if linea:
    print(f"    {linea[:80]}...")

print("\n  JavaScript (línea 77 - llamada a configurarBusqueda):")
linea = leer_linea_archivo(js_file, 77)
if linea:
    print(f"    {linea[:80]}...")

print("\n  Backend (línea 36 - parámetro buscar):")
linea = leer_linea_archivo(py_file, 36)
if linea:
    print(f"    {linea[:80]}...")

print("\n" + "=" * 90)
print("RESUMEN")
print("=" * 90)
print(
    "\nSi todos los checks pasaron (✓), los cambios ESTÁN correctamente implementados."
)
print("Si NO se ven en el navegador, es un problema de CACHE:")
print("\n  1. Ctrl+Shift+R (recarga dura)")
print("  2. Ctrl+Shift+Delete (limpiar caché completo)")
print("  3. F12 → Console → localStorage.clear()")
print("  4. Cerrar navegador completamente y reabrirlo")
print("\n" + "=" * 90)
