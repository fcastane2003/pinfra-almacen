import sys, os

sys.path.append(os.getcwd())
from app import app

with app.test_client() as client:
    # Login to obtain token
    login = client.post(
        "/api/auth/login", json={"username": "admin", "password": "admin123"}
    )
    print("LOGIN STATUS", login.status_code)
    print("LOGIN BODY", login.get_data(as_text=True))
    if login.status_code != 200:
        raise SystemExit("Login failed")
    token = login.get_json().get("access_token")
    headers = {"Authorization": f"Bearer {token}"}
    res = client.get("/api/inventario/productos", headers=headers)
    print("GET /api/inventario/productos", res.status_code)
    print(res.get_data(as_text=True))
