import requests
import re
import time

login_data = {"username": "admin", "password": "admin123"}
r = requests.post("http://127.0.0.1:5000/api/auth/login", json=login_data)
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Limpiar caché agregando timestamp
timestamp = int(time.time() * 1000)

modulos = {
    "compras": f"/compras?t={timestamp}",
    "inventario": f"/inventario?t={timestamp}",
    "requisiciones": f"/requisiciones?t={timestamp}",
}

print("EXTRACCION DE ENLACES CSS POR MODULO")
print("=" * 80)

for nom, ruta in modulos.items():
    r = requests.get(f"http://127.0.0.1:5000{ruta}", headers=headers, timeout=3)
    html = r.text

    print(f"\n📄 MODULO: {nom.upper()}")
    print("-" * 80)

    # Encontrar todos los <link> con stylesheet
    links = re.findall(r'<link[^>]*href="([^"]+)"[^>]*stylesheet', html)

    if not links:
        links = re.findall(r'<link[^>]*stylesheet[^>]*href="([^"]+)"', html)

    print(f"Total CSS links encontrados: {len(links)}")
    for i, link in enumerate(links, 1):
        css_name = link.split("/")[-1].split("?")[0]
        print(f"  {i}. {css_name:30} | Ruta: {link[:60]}")

    # Buscar specificamente visibility-fix.css
    if "visibility-fix.css" in html:
        print("\n  ✅ visibility-fix.css ENCONTRADO EN HTML")
    else:
        print("\n  ❌ visibility-fix.css NO ENCONTRADO EN HTML")

    # Buscar estilos inline que puedan estar ocultando texto
    opacity_low = len(re.findall(r"opacity\s*:\s*0\.[0-5]", html))
    print(f"\n  Elementos con opacity baja: {opacity_low}")
