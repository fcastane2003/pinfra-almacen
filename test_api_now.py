#!/usr/bin/env python3
import json
import requests
import time

time.sleep(2)

try:
    # Login first
    login_resp = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "cesar_carpio", "password": "Password123!"},
        timeout=5,
    )

    if login_resp.status_code == 200:
        token = login_resp.json().get("access_token")

        # Call API
        headers = {"Authorization": f"Bearer {token}"}
        resp = requests.get(
            "http://localhost:5000/api/permisos/permisos-usuario-actual",
            headers=headers,
            timeout=5,
        )

        data = resp.json()

        with open("api_response_test.json", "w") as f:
            json.dump(
                {
                    "status": resp.status_code,
                    "keys": list(data.keys()),
                    "data_sample": json.dumps(data, indent=2)[:2000],
                },
                f,
                indent=2,
            )

except Exception as e:
    with open("api_response_test.json", "w") as f:
        f.write(f"Error: {str(e)}")
