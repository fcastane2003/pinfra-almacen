import sys, os

sys.path.insert(0, os.getcwd())
from app import create_app
from src.routes.inventario import get_productos

app = create_app()
with app.app_context():
    with app.test_request_context("/api/inventario/productos?page=1"):
        try:
            # Llamar a la función original sin el decorator jwt
            resp = get_productos.__wrapped__()
            print("RESP:", resp)
        except Exception:
            import traceback

            traceback.print_exc()
