import requests
import json

url = "http://127.0.0.1:5000/api/auth/login"
payload = {"username": "admin", "password": "admin123"}
try:
    r = requests.post(url, json=payload, timeout=5)
    print("STATUS", r.status_code)
    try:
        print(r.json())
    except Exception:
        print(r.text)
except Exception as e:
    print("EXC", str(e))
