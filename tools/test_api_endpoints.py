#!/usr/bin/env python3
import requests, sys

BASE = "http://127.0.0.1:5000"
login_url = BASE + "/api/auth/login"
cred = {"username": "admin", "password": "admin123"}

try:
    r = requests.post(login_url, json=cred, timeout=10)
    print("LOGIN ->", r.status_code)
    try:
        body = r.json()
    except Exception:
        body = r.text
    print("BODY:", body)
    if isinstance(body, dict) and "access_token" in body:
        token = body["access_token"]
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        for ep in ["/api/inventario/categorias", "/api/inventario/estadisticas"]:
            url = BASE + ep
            try:
                rr = requests.get(url, headers=headers, timeout=10)
                print(f"CALL {ep} ->", rr.status_code)
                try:
                    print(rr.json())
                except Exception:
                    print(rr.text[:200])
            except Exception as e:
                print(f"ERROR calling {ep}:", e)
    else:
        print("No access_token returned; aborting.")
except Exception as e:
    print("ERROR", e)
    sys.exit(2)
