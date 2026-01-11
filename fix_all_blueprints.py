"""
Remove all url_prefix from register_blueprint calls in app.py
"""

import re

with open("app.py", "r", encoding="utf-8") as f:
    content = f.read()

# List of blueprints to fix (all except those that are explicitly noted as having internal prefix)
blueprints_to_fix = [
    "inventario_bp",
    "requisiciones_bp",
    "usuarios_bp",
    "compras_bp",
    "reportes_bp",
    "configuracion_bp",
    "permisos_bp",
    "proveedores_bp",
    "alertas_bp",
    "sistema_bp",
    "ia_bp",
]

for bp in blueprints_to_fix:
    # Pattern: app.register_blueprint(bp_name, url_prefix="/some/path")
    pattern = rf'app\.register_blueprint\({bp},\s*url_prefix="[^"]+"\)'
    replacement = f"app.register_blueprint({bp})"

    content = re.sub(pattern, replacement, content)
    print(f"✅ Fixed: {bp}")

with open("app.py", "w", encoding="utf-8") as f:
    f.write(content)

print("\n✅ All register_blueprint calls updated!")
