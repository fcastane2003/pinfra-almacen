from app import app

print("Rutas registradas:")
for rule in sorted(app.url_map.iter_rules(), key=lambda r: str(r)):
    print(f"{rule} -> {rule.endpoint}")
