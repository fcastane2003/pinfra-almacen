import requests, json

url = "http://127.0.0.1:5000/api/auth/login"
payload = {"username": "admin", "password": "admin123"}
try:
    r = requests.post(url, json=payload, timeout=15)
    print(r.status_code)
    for k, v in r.headers.items():
        print(f"{k}: {v}")
    print("\nBODY:")
    print(r.text)
except Exception as e:
    print("ERROR", e)
