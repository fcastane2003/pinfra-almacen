#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para validar que la búsqueda está implementada correctamente
"""

import os
import sys
import re


def validar_archivo(ruta, patrones, nombre):
    """Valida que un archivo contenga los patrones esperados"""
    print(f"\n✓ Validando {nombre}...")

    if not os.path.exists(ruta):
        print(f"  ✗ ERROR: Archivo no encontrado: {ruta}")
        return False

    with open(ruta, "r", encoding="utf-8") as f:
        contenido = f.read()

    todos_encontrados = True
    for patron, descripcion in patrones:
        if re.search(patron, contenido, re.IGNORECASE | re.MULTILINE):
            print(f"  ✓ {descripcion}")
        else:
            print(f"  ✗ {descripcion} - NO ENCONTRADO")
            todos_encontrados = False

    return todos_encontrados


# Validaciones
print("=" * 80)
print("VALIDACIÓN DE IMPLEMENTACIÓN DE BÚSQUEDA EN INVENTARIO")
print("=" * 80)

resultados = {}

# 1. Validar HTML
html_patrones = [
    (r'id="campoBusqueda"', "Campo de búsqueda por nombre/SKU"),
    (r'id="btnLimpiarBusqueda"', "Botón limpiar búsqueda"),
    (r'id="grupoLetras"', "Grupo de botones de letras"),
    (r'placeholder="Buscar por nombre, SKU o descripción', "Placeholder correcto"),
    (r'data-letra="todos"', "Botón 'Todos' inicial"),
    (r"\?v=5\.0", "Versión del inventario.js actualizada a v5.0"),
]
resultados["HTML"] = validar_archivo(
    "templates/modules/inventario.html",
    html_patrones,
    "HTML (templates/modules/inventario.html)",
)

# 2. Validar API Client JavaScript
api_patrones = [
    (
        r'getProductos:\s*async\s*\(page\s*=\s*1,\s*per_page\s*=\s*10,\s*buscar\s*=\s*"",\s*letra\s*=\s*""',
        "Método getProductos con parámetros de búsqueda",
    ),
    (r"encodeURIComponent\(buscar\)", "Encoding de parámetro buscar"),
    (r"encodeURIComponent\(letra\)", "Encoding de parámetro letra"),
]
resultados["API"] = validar_archivo(
    "static/js/api-client.js", api_patrones, "API Client (static/js/api-client.js)"
)

# 3. Validar JavaScript Frontend
js_patrones = [
    (r'let busquedaActual\s*=\s*""', "Variable global busquedaActual"),
    (r'let letraActual\s*=\s*""', "Variable global letraActual"),
    (r"configurarBusqueda\(\)", "Llamada a configurarBusqueda()"),
    (r"function configurarBusqueda\(\)", "Función configurarBusqueda definida"),
    (r"document\.getElementById\(\'campoBusqueda\'\)", "Acceso a campo de búsqueda"),
    (r"addEventListener\(\'input\'", "Evento input en búsqueda"),
    (r"for\s*\(\s*let\s*i\s*=\s*65;\s*i\s*<=\s*90", "Loop para generar botones A-Z"),
    (r"\.letra-filter", "Clase letra-filter para botones"),
]
resultados["JavaScript"] = validar_archivo(
    "static/js/inventario.js",
    js_patrones,
    "JavaScript Frontend (static/js/inventario.js)",
)

# 4. Validar Backend Python
py_patrones = [
    (r'buscar\s*=\s*request\.args\.get\("buscar"', "Parámetro buscar en GET"),
    (r'filtro_letra\s*=\s*request\.args\.get\("letra"', "Parámetro letra en GET"),
    (r'Producto\.nombre\.ilike\(f"%{buscar}%"\)', "Filtro por nombre"),
    (r'Producto\.sku\.ilike\(f"%{buscar}%"\)', "Filtro por SKU"),
    (r'Producto\.descripcion\.ilike\(f"%{buscar}%"\)', "Filtro por descripción"),
    (r'Producto\.nombre\.ilike\(f"{filtro_letra}%"\)', "Filtro por letra inicial"),
    (r"query\.order_by\(Producto\.sku\)", "Ordenamiento por SKU"),
]
resultados["Backend"] = validar_archivo(
    "src/routes/inventario.py", py_patrones, "Backend Python (src/routes/inventario.py)"
)

# Resumen
print("\n" + "=" * 80)
print("RESUMEN DE VALIDACIÓN")
print("=" * 80)

todos_ok = True
for componente, ok in resultados.items():
    estado = "✓ OK" if ok else "✗ FALLÓ"
    print(f"{componente}: {estado}")
    if not ok:
        todos_ok = False

print("=" * 80)

if todos_ok:
    print("\n✓✓✓ TODOS LOS COMPONENTES VALIDADOS CORRECTAMENTE ✓✓✓\n")
    print("Próximos pasos:")
    print("1. Recarga el navegador con Ctrl+Shift+R (recarga dura)")
    print("2. Ve a la sección de Inventario")
    print("3. Deberías ver:")
    print("   - Campo de búsqueda con ícono 🔍")
    print("   - Botones A-Z para filtrar por letra")
    print("   - Botón X para limpiar búsqueda")
    sys.exit(0)
else:
    print("\n✗ ALGUNOS COMPONENTES NO ESTÁN CORRECTAMENTE IMPLEMENTADOS\n")
    sys.exit(1)
