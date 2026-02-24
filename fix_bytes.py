#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Leer el archivo como bytes para trabajar con la codificación exacta
with open("static/js/reportes.js", "rb") as f:
    content = f.read()

print(f"Tamaño original: {len(content)} bytes")

# Buscar todos los patrones problemáticos
# La comilla inteligente " es U+201C en UTF-8: E2 80 9C
smart_quote_utf8 = b"\xe2\x80\x9c"
i_grave = b"\xc3\xad"  # í en UTF-8 es C3 AD

# Buscar el patrón: í" seguido de "rdenes"
# que sería: C3 AD E2 80 9C 72 64...
problema1 = i_grave + smart_quote_utf8

# Vamos a buscar y reemplazar
nuevas_ocurrencias = 0
if problema1 in content:
    # Reemplazar con Ó (UTF-8: C3 93)
    o_grave = b"\xc3\x93"
    content = content.replace(problema1, o_grave)
    nuevas_ocurrencias = 1
    print(f'[OK] Reemplazado patrón í"+  Ó')

# También reemplazar NÂº si existe
# Â = C3 82,  º = C2 BA
n_a = b"N\xc3\x82\xc2\xba"
n_ordinal = b"N\xc2\xba"  # Nº

if n_a in content:
    content = content.replace(n_a, n_ordinal)
    print(f"[OK] Reemplazado NÂº → Nº")

# Escribir el archivo
with open("static/js/reportes.js", "wb") as f:
    f.write(content)

print(f"Tamaño nuevo: {len(content)} bytes")
print("[COMPLETADO] Archivo actualizado")

# Verificar
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    lines = f.readlines()
    print(f"\nVerificación:")
    print(f"  Línea 295: {repr(lines[294][:60])}")
    print(f"  Línea 599: {repr(lines[598][:80])}")
