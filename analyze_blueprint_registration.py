"""
Remove url_prefix from register_blueprint calls in app.py
Now that we removed url_prefix from blueprint definitions
"""

import re

with open("app.py", "r", encoding="utf-8") as f:
    content = f.read()

# Define blueprints that have internal url_prefix
blueprints_with_internal_prefix = [
    "gateway_bp",
    "monitoring_bp",
    "compliance_bp",
]

# For other blueprints, we need to add back the url_prefix to their definition
# and remove it from register_blueprint

# Pattern to find register_blueprint calls with url_prefix
pattern = r"app\.register_blueprint\((\w+),\s*url_prefix=['\"]([^'\"]+)['\"]\)"

# For blueprints that have internal prefix, keep as-is
# For others, we need to be careful

# Actually, let's take a different approach:
# We'll add the url_prefix BACK to the blueprint definitions
# and remove them from register_blueprint calls

print("Analysis of current state:")
print("=" * 80)

# Find all register_blueprint calls
for match in re.finditer(pattern, content):
    bp_name = match.group(1)
    url_prefix = match.group(2)
    if bp_name in blueprints_with_internal_prefix:
        print(f"⚠️  {bp_name:20} - Has internal prefix (keep url_prefix in blueprint)")
    else:
        print(
            f"🔧 {bp_name:20} - url_prefix '{url_prefix}' should be in blueprint, not register_blueprint"
        )

print("\n" + "=" * 80)
print(
    "Note: Manual restoration needed. Blueprints should define url_prefix themselves."
)
print("register_blueprint calls should NOT add additional url_prefix.")
