"""
Fix route paths in blueprints
Remove redundant resource name from route decorator
"""

import re
import os

fixes = [
    {
        "file": "src/routes/usuarios.py",
        "resource": "usuarios",
        "changes": [
            ("/usuarios", "/"),
        ],
    },
    {
        "file": "src/routes/requisiciones.py",
        "resource": "requisiciones",
        "changes": [
            ("/requisiciones", "/"),
        ],
    },
    {
        "file": "src/routes/inventario.py",
        "resource": "inventario",
        "changes": [
            ("/inventario", "/"),
        ],
    },
    {
        "file": "src/routes/compras.py",
        "resource": "compras",
        "changes": [
            ("/compras", "/"),
        ],
    },
    {
        "file": "src/routes/reportes.py",
        "resource": "reportes",
        "changes": [
            ("/reportes", "/"),
        ],
    },
    {
        "file": "src/routes/configuracion.py",
        "resource": "configuracion",
        "changes": [
            ("/configuracion", "/"),
        ],
    },
]

for fix_info in fixes:
    filepath = fix_info["file"]
    resource = fix_info["resource"]

    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        continue

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    for old_path, new_path in fix_info["changes"]:
        # Replace @blueprint_bp.route('/resource' with @blueprint_bp.route('/'
        pattern = f"@\\w+_bp.route\\(['\\\"{old_path}['\\\"\\]"
        replacement = f"@*_bp.route('{new_path}"

        # More direct approach
        content = content.replace(f"route('{old_path}'", f"route('{new_path}'")
        content = content.replace(f'route("{old_path}"', f'route("{new_path}"')

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"✅ Fixed {filepath}: {resource}/*")

print("\n✅ All routes fixed!")
