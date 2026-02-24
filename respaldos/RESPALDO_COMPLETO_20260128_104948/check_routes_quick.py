#!/usr/bin/env python3
"""Quick route check"""
from app import create_app

app = create_app()
routes = [
    r.rule
    for r in app.url_map.iter_rules()
    if "inventario" in r.rule and "productos" in r.rule
]
for r in sorted(routes):
    print(r)
