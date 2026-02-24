import re

with open("generar_3_reportes_flujo_inventario.py", "r", encoding="utf-8") as f:
    content = f.read()

# Reemplazar símbolos unicode con ASCII
replacements = {
    "→": "->",
    "✓": "[OK]",
    "⚠️": "[!]",
    "✅": "[OK]",
    "💾": "[*]",
    "📊": "[INFO]",
    "💰": "[VALORES]",
    "é": "e",
    "á": "a",
    "í": "i",
    "ó": "o",
    "ú": "u",
    "Á": "A",
    "É": "E",
    "Í": "I",
    "Ó": "O",
    "Ú": "U",
}

for k, v in replacements.items():
    content = content.replace(k, v)

with open("generar_3_reportes_flujo_inventario.py", "w", encoding="utf-8") as f:
    f.write(content)

print("[OK] Archivo limpiado de caracteres especiales")
