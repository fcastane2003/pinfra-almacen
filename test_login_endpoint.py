import requests
import json

url = 'http://localhost:5000/api/auth/test-login'
data = {'username': 'admin', 'password': 'admin123'}

try:
    response = requests.post(url, json=data, timeout=10)
    print(f'Status Code: {response.status_code}')
    print(f'Response: {response.json()}')
except Exception as e:
    print(f'Error: {e}')