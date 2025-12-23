import os
import json

# Ruta de los íconos y manifest
ICON_DIR = os.path.join('static', 'icons')
MANIFEST_PATH = os.path.join('static', 'manifest.json')

# Tamaños de íconos requeridos para PWA
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# Verifica y reporta íconos faltantes
faltantes = []
for size in ICON_SIZES:
    filename = f'icon-{size}x{size}.png'
    path = os.path.join(ICON_DIR, filename)
    if not os.path.exists(path):
        faltantes.append(filename)

if faltantes:
    print('❌ Faltan los siguientes íconos en static/icons:')
    for f in faltantes:
        print(' -', f)
else:
    print('✅ Todos los íconos requeridos existen en static/icons')

# Verifica que el manifest apunte solo a íconos existentes
if os.path.exists(MANIFEST_PATH):
    with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
        manifest = json.load(f)
    for icon in manifest.get('icons', []):
        src = icon['src']
        file = os.path.basename(src)
        if not os.path.exists(os.path.join(ICON_DIR, file)):
            print(f'❌ El manifest apunta a un ícono inexistente: {src}')
else:
    print('❌ No se encontró static/manifest.json')
