#!/usr/bin/env python
import requests
import json

try:
    response = requests.get(
        "http://127.0.0.1:5000/api/reportes/analisis-peps-fifo", timeout=5
    )
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f'Exito: {data["success"]}')
        print(f'Productos: {data["resumen"]["productos_analizados"]}')
    elif response.status_code == 401:
        print("Necesita autenticacion JWT")
    elif response.status_code == 500:
        print("Error 500 en el servidor")
        print(response.text[:500])
    else:
        print(f"Error {response.status_code}")
        print(response.text[:300])
except Exception as e:
    print(f"Error de conexion: {str(e)}")
