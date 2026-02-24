#!/usr/bin/env python3
"""
Limpiar caracteres especiales/emojis del archivo reportes.js
"""

with open('static/js/reportes.js', 'r', encoding='utf-8') as f:
    content = f.read()

# Reemplazar emojis y caracteres dañados
content = content.replace('ðŸ"‹', '')  # Emoji de block/table dañado
content = content.replace('ðŸ›'', '')  # Emoji de carrito dañado
content = content.replace('ðŸ"„', '')  # Emoji de documento dañado
content = content.replace('âŒ', '')   # Carácter dañado
content = content.replace('ðŸ"', '')   # Emoji dañado
content = content.replace('ðŸ"¦', '') # Emoji dañado
content = content.replace('ðŸ' , '')   # Emoji dañado

# También limpiar espacios raros
import re
content = re.sub(r'[\x00-\x08\x0B-\x0C\x0E-\x1F\x7F]', '', content)

with open('static/js/reportes.js', 'w', encoding='utf-8') as f:
    f.write(content)

print("✓ Archivo limpiado")
