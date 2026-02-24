import requests
import json

# Login
resp_login = requests.post(
    "http://127.0.0.1:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
)

if resp_login.status_code == 200:
    token = resp_login.json().get("access_token")

    # Get requisiciones - página 1 con 10 items
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(
        "http://127.0.0.1:5000/api/requisiciones/requisiciones?page=1&per_page=10",
        headers=headers,
    )

    if resp.status_code == 200:
        data = resp.json()
        print(f"PÁGINA 1 (per_page=10):")
        print("=" * 50)
        print(f'Total en BD: {data.get("total", 0)}')
        print(f'Página actual: {data.get("current_page", 0)}')
        print(f'Total páginas: {data.get("pages", 0)}')
        print(f'Items en esta página: {len(data.get("data", []))}')
        print()
        print("IDs en orden (DESCENDENTE esperado):")
        for i, req in enumerate(data.get("data", [])):
            print(f"  [{i+1:2d}] ID {req.get('id'):3d}")

        # Verificar si es ASC o DESC
        ids = [req.get("id") for req in data.get("data", [])]
        if ids:
            is_ascending = ids[0] < ids[-1]
            is_descending = ids[0] > ids[-1]
            print()
            print(f"Orden detectado:")
            print(f"  Primero: ID {ids[0]}, Último: ID {ids[-1]}")
            if is_descending:
                print(f"  ✅ DESCENDENTE (CORRECTO)")
            elif is_ascending:
                print(f"  ❌ ASCENDENTE (INCORRECTO)")
            else:
                print(f"  ? NO DETERMINADO")
