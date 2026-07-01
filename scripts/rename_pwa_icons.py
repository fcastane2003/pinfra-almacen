import os
import shutil

# Ruta base
BASE = os.path.dirname(os.path.dirname(__file__))
ICONS_DIR = os.path.join(BASE, 'static', 'icons')
MANIFEST = os.path.join(BASE, 'static', 'manifest.json')

# Mapeo de nombres originales a nuevos
icon_map = {
    'icon-72x72.png': 'icon-72x72-v2.png',
    'icon-96x96.png': 'icon-96x96-v2.png',
    'icon-128x128.png': 'icon-128x128-v2.png',
    'icon-144x144.png': 'icon-144x144-v2.png',
    'icon-152x152.png': 'icon-152x152-v2.png',
    'icon-192x192.png': 'icon-192x192-v2.png',
    'icon-384x384.png': 'icon-384x384-v2.png',
    'icon-512x512.png': 'icon-512x512-v2.png',
}

# Renombrar archivos de íconos
for old, new in icon_map.items():
    old_path = os.path.join(ICONS_DIR, old)
    new_path = os.path.join(ICONS_DIR, new)
    if os.path.exists(old_path):
        shutil.move(old_path, new_path)
        print(f'Renombrado: {old} -> {new}')

# Actualizar manifest.json
with open(MANIFEST, 'r', encoding='utf-8') as f:
    manifest = f.read()
for old, new in icon_map.items():
    manifest = manifest.replace(old, new)
with open(MANIFEST, 'w', encoding='utf-8') as f:
    f.write(manifest)
print('Manifest.json actualizado.')
