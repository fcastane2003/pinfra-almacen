"""
Fix URL prefix duplication in blueprints
"""

import re
import os

routes_dir = "src/routes"
files_to_fix = [
    "usuarios.py",
    "sistema.py",
    "requisiciones.py",
    "reportes.py",
    "permisos.py",
    "monitoring_routes.py",
    "inventario.py",
    "ia.py",
    "gateway_admin.py",
    "configuracion.py",
    "compras.py",
    "compliance_routes.py",
    "auth_2fa.py",
    "alertas.py",
]

for file in files_to_fix:
    filepath = os.path.join(routes_dir, file)
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        continue

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Find Blueprint declaration with url_prefix
    pattern = (
        r"Blueprint\(['\"](\w+)['\"],\s*__name__,\s*url_prefix=['\"]([^'\"]+)['\"]\)"
    )
    match = re.search(pattern, content)

    if match:
        blueprint_name = match.group(1)
        url_prefix = match.group(2)

        # Replace with url_prefix=""
        new_content = re.sub(
            pattern,
            f"Blueprint('{blueprint_name}', __name__, url_prefix=\"\")",
            content,
        )

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)

        print(f"✅ {file:25} - Removed url_prefix='{url_prefix}'")
    else:
        print(f"⚠️  {file:25} - No url_prefix found")

print("\n✅ All blueprints fixed!")
print("\n📝 Remember: URL prefixes are now ONLY in app.py register_blueprint() calls")
