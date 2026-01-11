"""
Restore url_prefix to blueprint definitions and remove from app.py register_blueprint
"""

import re
import os

# Map of files and their url_prefix values
blueprint_fixes = [
    ("src/routes/usuarios.py", "usuarios_bp", "/api/usuarios"),
    ("src/routes/sistema.py", "sistema_bp", "/api/sistema"),
    ("src/routes/requisiciones.py", "requisiciones_bp", "/api/requisiciones"),
    ("src/routes/reportes.py", "reportes_bp", "/api/reportes"),
    ("src/routes/permisos.py", "permisos_bp", "/api/permisos"),
    ("src/routes/monitoring_routes.py", "monitoring_bp", "/api/monitoring"),
    ("src/routes/inventario.py", "inventario_bp", "/api/inventario"),
    ("src/routes/ia.py", "ia_bp", "/api/ia"),
    ("src/routes/gateway_admin.py", "gateway_bp", "/api/gateway"),
    ("src/routes/configuracion.py", "configuracion_bp", "/api/configuracion"),
    ("src/routes/compras.py", "compras_bp", "/api/compras"),
    ("src/routes/compliance_routes.py", "compliance_bp", "/api/compliance"),
    ("src/routes/auth_2fa.py", "auth_2fa_bp", "/api/auth/2fa"),
    ("src/routes/alertas.py", "alertas_bp", "/api/alertas"),
]

print("Restoring url_prefix to blueprint definitions...")
print("=" * 80)

for filepath, bp_name, url_prefix in blueprint_fixes:
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        continue

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # Find Blueprint with empty url_prefix and replace with actual prefix
    pattern = f"Blueprint\\(['\\\"]({bp_name.replace('_bp', '')})['\\\"],\\s*__name__,\\s*url_prefix=['\\\"][\"]"
    new_definition = f'Blueprint("{bp_name.replace("_bp", "")}", __name__, url_prefix="{url_prefix}")'

    # More robust approach
    if 'url_prefix=""' in content:
        old_pattern = r'Blueprint\(\s*(["\'])(\w+)\1,\s*__name__,\s*url_prefix\s*=\s*(["\'])[\3\s*\)\s*'
        # This is getting too complex, let's do it manually for each file

        # Find the Blueprint line
        lines = content.split("\n")
        for i, line in enumerate(lines):
            if "Blueprint(" in line and "__name__" in line and 'url_prefix=""' in line:
                # Replace url_prefix="" with url_prefix="<actual_prefix>"
                lines[i] = re.sub(
                    r'url_prefix\s*=\s*["\'][\"]', f'url_prefix="{url_prefix}"', line
                )
                break

        new_content = "\n".join(lines)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(new_content)

        print(f"✅ {filepath:35} - Restored url_prefix='{url_prefix}'")
    else:
        print(f"⚠️  {filepath:35} - url_prefix already has value or structure different")

print("\n" + "=" * 80)
print("Now you need to remove url_prefix from register_blueprint calls in app.py")
print("Change: app.register_blueprint(bp_name, url_prefix='/...')")
print("To:     app.register_blueprint(bp_name)")
