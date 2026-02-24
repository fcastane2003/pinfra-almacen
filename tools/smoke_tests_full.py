#!/usr/bin/env python3
import requests

BASE = "http://127.0.0.1:5000"
login_url = BASE + "/api/auth/login"
cred = {"username": "admin", "password": "admin123"}

endpoints = [
    "/api/inventario/productos",
    "/api/inventario/productos/1",
    # compras namespace
    "/api/compras/ordenes",
    "/api/compras/ordenes/1",
    "/api/compras/facturas",
    "/api/compras/facturas/1",
    # dashboard / audit endpoints that surface requisiciones
    "/api/dashboard/requisiciones",
    # automatización / compras helpers
    "/api/compras/automatizacion/requisiciones-pendientes-oc",
    # keep inventory lot endpoint (may be namespaced differently)
    "/api/inventario/lotes",
]

try:
    r = requests.post(login_url, json=cred, timeout=10)
    print("LOGIN", r.status_code)
    try:
        body = r.json()
    except Exception:
        body = r.text
    print("BODY:", body)
    if isinstance(body, dict) and "access_token" in body:
        token = body["access_token"]
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}
        for ep in endpoints:
            url = BASE + ep
            try:
                rr = requests.get(url, headers=headers, timeout=10)
                print(f"CALL {ep} ->", rr.status_code)
                try:
                    print(rr.json())
                except Exception:
                    print(rr.text[:1000])
            except Exception as e:
                print(f"ERROR calling {ep}:", e)
    else:
        print("No access_token returned; aborting.")
except Exception as e:
    print("ERROR", e)
