#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificación directa del servidor Flask
"""

import requests
import json
import time

print("=" * 100)
print("VERIFICACIÓN DIRECTA DEL SERVIDOR FLASK")
print("=" * 100)

# Intentar conectar al servidor
urls_a_probar = [
    "http://localhost:5000",
    "http://127.0.0.1:5000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

servidor_disponible = None
for url in urls_a_probar:
    try:
        print(f"\n[*] Intentando conectar a {url}...", end=" ")
        response = requests.get(url, timeout=2)
        if response.status_code == 200:
            print("✓ CONECTADO")
            servidor_disponible = url
            break
        else:
            print(f"✗ Status {response.status_code}")
    except Exception as e:
        print(f"✗ Error: {str(e)[:50]}")

if not servidor_disponible:
    print("\n" + "!" * 100)
    print("ERROR: NO SE PUEDE CONECTAR AL SERVIDOR FLASK")
    print("El servidor NO está ejecutándose en localhost:5000 o localhost:8000")
    print("\nDEBES INICIAR EL SERVIDOR PRIMERO:")
    print("  1. Abre una terminal")
    print("  2. Ejecuta: python app.py")
    print("  3. Espera a que diga 'Running on http://localhost:5000'")
    print("!" * 100)
    exit(1)

print(f"\n✓ Servidor encontrado en: {servidor_disponible}")

# Verificar archivos locales primero
print("\n[0] Verificando archivos en disco...")

import os

files_to_check = [
    ("templates/modules/inventario.html", "HTML Template"),
    ("static/js/inventario.js", "JavaScript Frontend"),
    ("static/js/api-client.js", "JavaScript API Client"),
    ("src/routes/inventario.py", "Backend Route"),
]

all_good = True
for filepath, descripcion in files_to_check:
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            contenido = f.read()

        print(f"\n  [{descripcion}]")
        print(f"    ✓ Archivo existe: {filepath}")
        print(f"    Tamaño: {len(contenido)} bytes")

        # Verificaciones específicas
        if "inventario.html" in filepath:
            if 'id="campoBusqueda"' in contenido:
                print(f"    ✓ Campo de búsqueda presente")
            if "?v=5.0" in contenido:
                print(f"    ✓ Versión v5.0 presente")
        elif "inventario.js" in filepath and "api-client" not in filepath:
            if "function configurarBusqueda()" in contenido:
                print(f"    ✓ Función configurarBusqueda presente")
            if "let busquedaActual" in contenido:
                print(f"    ✓ Variable busquedaActual presente")
        elif "api-client.js" in filepath:
            if 'buscar = ""' in contenido:
                print(f"    ✓ Parámetro buscar presente")
    else:
        print(f"\n  ✗ {descripcion} - ARCHIVO NO EXISTE: {filepath}")
        all_good = False

# Ahora obtener la página de inventario
print("\n[1] Intentando obtener página de Inventario desde el servidor...")
try:
    response = requests.get(f"{servidor_disponible}/inventario", timeout=5)
    if response.status_code == 200:
        print("  ✓ Página cargada correctamente")
        html_content = response.text

        # Buscar elementos clave
        print("\n[2] Verificando elementos de búsqueda en el HTML recibido...")

        elementos_buscar = [
            ('id="campoBusqueda"', "Campo de búsqueda"),
            ('id="btnLimpiarBusqueda"', "Botón limpiar"),
            ('id="grupoLetras"', "Grupo de letras A-Z"),
            ("?v=5.0", "Versión v5.0 del JS"),
            (
                'placeholder="Buscar por nombre, SKU o descripción',
                "Placeholder de búsqueda",
            ),
        ]

        encontrados = 0
        for patron, descripcion in elementos_buscar:
            if patron in html_content:
                print(f"  ✓ {descripcion}")
                encontrados += 1
            else:
                print(f"  ✗ {descripcion} - NO ENCONTRADO")

        if encontrados == len(elementos_buscar):
            print(
                f"\n  ✓✓✓ Todos los elementos están presentes en el HTML del servidor"
            )
        else:
            print(
                f"\n  ⚠️  Solo {encontrados}/{len(elementos_buscar)} elementos encontrados"
            )

    else:
        print(f"  ✗ Error: Status {response.status_code}")
        exit(1)

except Exception as e:
    print(f"  ✗ Error al obtener página: {e}")
    exit(1)

# Probar la API directamente
print("\n[3] Probando API de búsqueda...")
try:
    # Test 1: Sin búsqueda
    print("\n  Test 1: GET /api/inventario/productos (sin búsqueda)")
    resp = requests.get(
        f"{servidor_disponible}/api/inventario/productos?page=1&per_page=5", timeout=5
    )
    if resp.status_code == 200:
        data = resp.json()
        print(f"    ✓ Status 200 | {len(data.get('items', []))} productos")
    else:
        print(f"    ✗ Status {resp.status_code}")

    # Test 2: Con búsqueda
    print("\n  Test 2: GET /api/inventario/productos?buscar=bolsa")
    resp = requests.get(
        f"{servidor_disponible}/api/inventario/productos?page=1&per_page=5&buscar=bolsa",
        timeout=5,
    )
    if resp.status_code == 200:
        data = resp.json()
        print(f"    ✓ Status 200 | {len(data.get('items', []))} productos encontrados")
        if data.get("items"):
            print(f"    Primer resultado: {data['items'][0].get('nombre', 'N/A')[:50]}")
    else:
        print(f"    ✗ Status {resp.status_code}")

    # Test 3: Con letra
    print("\n  Test 3: GET /api/inventario/productos?letra=B")
    resp = requests.get(
        f"{servidor_disponible}/api/inventario/productos?page=1&per_page=5&letra=B",
        timeout=5,
    )
    if resp.status_code == 200:
        data = resp.json()
        print(f"    ✓ Status 200 | {len(data.get('items', []))} productos con letra B")
        if data.get("items"):
            print(f"    Primer resultado: {data['items'][0].get('nombre', 'N/A')[:50]}")
    else:
        print(f"    ✗ Status {resp.status_code}")

except Exception as e:
    print(f"    ✗ Error en API: {e}")

# Verificar archivos estáticos
print("\n[4] Probando archivos estáticos...")
archivos_estaticos = [
    ("/static/js/inventario.js", "inventario.js"),
    ("/static/js/api-client.js", "api-client.js"),
]

for ruta, nombre in archivos_estaticos:
    try:
        resp = requests.get(f"{servidor_disponible}{ruta}", timeout=5)
        if resp.status_code == 200:
            tamaño = len(resp.text)
            # Verificar contenido
            if "configurarBusqueda" in resp.text or "busquedaActual" in resp.text:
                print(f"  ✓ {nombre} ({tamaño} bytes) - Contiene código de búsqueda")
            else:
                print(
                    f"  ⚠️  {nombre} ({tamaño} bytes) - NO contiene código de búsqueda"
                )
        else:
            print(f"  ✗ {nombre} - Error {resp.status_code}")
    except Exception as e:
        print(f"  ✗ {nombre} - {str(e)[:50]}")

print("\n" + "=" * 100)
print("CONCLUSIÓN")
print("=" * 100)
print(
    """
Si todos los checks pasaron (✓):
  → Los cambios ESTÁN en el servidor
  → El problema es del NAVEGADOR (caché persistente)
  → Prueba: Abre DevTools (F12) → Network → verifica que inventario.js es v5.0
  
Si algunos checks fallaron (✗):
  → Los archivos no se actualizaron correctamente
  → Contacta para revisar la implementación
"""
)
