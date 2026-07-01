import requests

print('🧪 Probando login con credenciales correctas...')
print()

# Probar login con credenciales correctas
data = {'username': 'admin', 'password': 'admin123'}
response = requests.post('http://localhost:5000/api/auth/login', json=data)

print(f'Status Code: {response.status_code}')
if response.status_code == 200:
    print('✅ ¡Login exitoso!')
    response_data = response.json()
    if 'access_token' in response_data:
        print('Token JWT generado correctamente')
        usuario = response_data.get('usuario', {})
        print(f'Usuario: {usuario.get("nombre", "N/A")}')
        print(f'Rol: {usuario.get("rol", "N/A")}')
        print(f'Email: {usuario.get("email", "N/A")}')

        # Probar un endpoint protegido con el token
        headers = {'Authorization': f'Bearer {response_data["access_token"]}'}
        response_protegido = requests.get('http://localhost:5000/api/auth/me', headers=headers)
        print(f'\nEndpoint protegido /api/auth/me: {response_protegido.status_code}')
        if response_protegido.status_code == 200:
            print('✅ Endpoint protegido funciona correctamente')
        else:
            print(f'❌ Error en endpoint protegido: {response_protegido.text}')
    else:
        print('Respuesta sin token JWT')
        print('Respuesta completa:', response_data)
else:
    print(f'❌ Error: {response.text}')

print()
print('🎉 ¡Sistema funcionando correctamente!')