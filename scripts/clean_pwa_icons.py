import os
import json

# Rutas
BASE = os.path.dirname(os.path.dirname(__file__))
ICONS_DIR = os.path.join(BASE, 'static', 'icons')
MANIFEST = os.path.join(BASE, 'static', 'manifest.json')

# Íconos v2
icon_files = [
    'icon-72x72-v2.png',
    'icon-96x96-v2.png',
    'icon-128x128-v2.png',
    'icon-144x144-v2.png',
    'icon-152x152-v2.png',
    'icon-192x192-v2.png',
    'icon-384x384-v2.png',
    'icon-512x512-v2.png',
]

# Eliminar íconos viejos (que no sean v2 ni screenshots)
for f in os.listdir(ICONS_DIR):
    if f.startswith('icon-') and not f.endswith('-v2.png') and not f.startswith('screenshot'):
        try:
            os.remove(os.path.join(ICONS_DIR, f))
            print(f'Eliminado: {f}')
        except Exception as e:
            print(f'No se pudo eliminar {f}: {e}')

# Actualizar manifest.json para que solo apunte a los íconos v2
with open(MANIFEST, 'r', encoding='utf-8') as f:
    manifest = json.load(f)

new_icons = []
for f in icon_files:
    size = f.split('-')[1].replace('x', 'x').replace('-v2.png', '')
    new_icons.append({
        "src": f"/static/icons/{f}",
        "sizes": size,
        "type": "image/png",
        "purpose": "maskable any"
    })
manifest['icons'] = new_icons

with open(MANIFEST, 'w', encoding='utf-8') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)
print('Manifest.json actualizado solo con íconos v2.')
