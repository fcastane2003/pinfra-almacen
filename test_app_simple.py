import sys
import traceback

print("[INICIO] Probando importaciones...")

try:
    print("[1] Importando app...")
    from app import create_app

    print("[OK] create_app importado")

    print("[2] Creando app...")
    app = create_app()
    print("[OK] app creada")

    print("[3] Verificando blueprints...")
    print(f"    Blueprints registrados: {len(app.blueprints)}")
    for name in app.blueprints:
        print(f"    - {name}")

    print("[4] Iniciando servidor...")
    app.run(host="127.0.0.1", port=5000, debug=False)

except Exception as e:
    print(f"\n[ERROR] {type(e).__name__}: {e}")
    print("\n[TRACEBACK]")
    traceback.print_exc()
    sys.exit(1)
