import requests
import json

# Login
login_data = {"username": "admin", "password": "admin123"}
r = requests.post("http://127.0.0.1:5000/api/auth/login", json=login_data)
token = r.json()["access_token"]

headers = {"Authorization": f"Bearer {token}"}

# Test de datos
apis = {
    "Productos": "http://127.0.0.1:5000/api/inventario/productos?page=1&per_page=1",
    "Requisiciones": "http://127.0.0.1:5000/api/requisiciones/?page=1&per_page=1",
    "Órdenes Compra": "http://127.0.0.1:5000/api/compras/ordenes?page=1&per_page=1",
    "Usuarios": "http://127.0.0.1:5000/api/usuarios/?page=1&per_page=1",
}

print("=== DATOS EN LA BASE DE DATOS ===\n")
for nombre, url in apis.items():
    try:
        r = requests.get(url, headers=headers)
        if r.status_code == 200:
            data = r.json()
            total = data.get("total", "N/A")
            print(f"{nombre:20} Total: {total}")
    except Exception as e:
        print(f"{nombre:20} ERROR: {str(e)[:40]}")

# Test de módulos accesibles
print("\n=== ACCESO A MÓDULOS ===\n")
modulos = [
    "inventario",
    "requisiciones",
    "compras",
    "reportes",
    "usuarios",
    "configuracion",
    "permisos",
    "ia",
    "alertas_recomendaciones",
]

for modulo in modulos:
    try:
        r = requests.get(f"http://127.0.0.1:5000/{modulo}", headers=headers, timeout=3)
        status = "✓ OK" if r.status_code == 200 else f"✗ {r.status_code}"
        print(f"{modulo:25} {status}")
    except Exception as e:
        print(f"{modulo:25} ✗ ERROR")

print("\n=== VERIFICACIÓN DE ELEMENTOS VISUALES ===\n")
r = requests.get("http://127.0.0.1:5000/inventario", headers=headers)
html = r.text

# Buscar nav lateral
sidebar_markers = ["nav-sidebar", "sidebar", "menu-left", "modulos-nav", "navbar-nav"]
found_nav = any(marker in html for marker in sidebar_markers)

# Buscar clases de color
color_markers = ["module-card", ".module-card", "linear-gradient", "gradient"]
found_colors = sum(1 for marker in color_markers if marker in html)

print(f"Navegación lateral encontrada: {found_nav}")
print(f"Marcadores de color encontrados: {found_colors}")
print(f"CSS modulo-universal cargado: {'modulo-universal.css' in html}")
