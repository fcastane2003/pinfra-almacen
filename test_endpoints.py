import requests

print('🧪 Probando endpoints de la API...')
print()

# Probar endpoint de status del sistema
print('1. Probando /api/sistema/status')
try:
    response = requests.get('http://localhost:5000/api/sistema/status')
    print(f'   Status Code: {response.status_code}')
    if response.status_code == 200:
        print('   ✅ Endpoint funciona correctamente')
        print(f'   Respuesta: {response.json()}')
    else:
        print(f'   ❌ Error: {response.text}')
except Exception as e:
    print(f'   ❌ Error de conexión: {e}')

print()

# Probar endpoint de login
print('2. Probando /api/auth/login')
try:
    data = {'username': 'admin', 'password': 'admin123'}
    response = requests.post('http://localhost:5000/api/auth/login', json=data)
    print(f'   Status Code: {response.status_code}')
    if response.status_code == 200:
        print('   ✅ Login exitoso')
        response_data = response.json()
        if 'access_token' in response_data:
            print('   Token JWT generado correctamente')
            usuario = response_data.get('usuario', {})
            print(f'   Usuario: {usuario.get("nombre", "N/A")}')
            print(f'   Rol: {usuario.get("rol", "N/A")}')
        else:
            print('   Respuesta sin token JWT')
    else:
        print(f'   ❌ Error: {response.text}')
except Exception as e:
    print(f'   ❌ Error de conexión: {e}')

print()

# Probar endpoint de test-login
print('3. Probando /api/auth/test-login')
try:
    data = {'username': 'admin', 'password': 'admin123'}
    response = requests.post('http://localhost:5000/api/auth/test-login', json=data)
    print(f'   Status Code: {response.status_code}')
    if response.status_code == 200:
        print('   ✅ Test login exitoso')
        response_data = response.json()
        if 'access_token' in response_data:
            print('   Token JWT generado correctamente')
        else:
            print('   Respuesta sin token JWT')
    else:
        print(f'   ❌ Error: {response.text}')
except Exception as e:
    print(f'   ❌ Error de conexión: {e}')

print()
print('✅ Pruebas completadas')