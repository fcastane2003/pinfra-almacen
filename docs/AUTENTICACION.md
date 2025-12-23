# 🔐 AUTENTICACIÓN Y SEGURIDAD

## JWT (JSON Web Tokens)

### Flujo de Token

```
1. Cliente → POST /api/auth/login
             { username, password }
                    ↓
2. Server → Valida credenciales
             Genera JWT tokens
                    ↓
3. Server → Responde con
             {
               "token": "eyJ...",
               "refresh_token": "eyJ...",
               "usuario": {...}
             }
                    ↓
4. Cliente → Almacena en localStorage['token']
             Incluye en cada request:
             Headers: { Authorization: Bearer <token> }
```

### Token Structure

```
Header: { "alg": "HS256", "typ": "JWT" }
Payload: { "sub": "1", "iat": 1234567890, "exp": 1234571490 }
Signature: HMAC-SHA256(header.payload, secret)
```

### Expiración

- **Access Token**: 8 horas
- **Refresh Token**: 30 días
- **CSRF Token**: Por sesión

---

## CSRF Protection

### Obtener Token CSRF

```javascript
async function getCsrfToken() {
  const response = await fetch('/api/auth/csrf-token');
  const data = await response.json();
  return data.csrf_token;
}
```

### Usar en Formularios

```javascript
const csrfToken = await getCsrfToken();

fetch('/api/endpoint', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${localStorage.getItem('token')}`,
    'X-CSRFToken': csrfToken,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(data)
});
```

---

## Rate Limiting

### Límites Actuales

| Endpoint | Límite | Ventana |
|----------|--------|---------|
| `/api/auth/login` | 5 req | 1 minuto |
| `/api/reportes/exportar` | 2 req | 1 minuto |
| Otros endpoints | 100 req | 1 minuto |

### Respuesta 429 (Too Many Requests)

```json
{
  "error": "Rate limit exceeded",
  "retry_after": 45
}
```

### Implementación

```python
from src.utils.rate_limiter import rate_limit_login

@bp.route('/login', methods=['POST'])
@rate_limit_login
def login():
    pass
```

---

## Encriptación de Contraseñas

### Almacenamiento Seguro

```python
from werkzeug.security import generate_password_hash, check_password_hash

# Crear usuario
password_hash = generate_password_hash('password123', method='pbkdf2:sha256')
usuario = Usuario(password_hash=password_hash)

# Verificar password
if check_password_hash(usuario.password_hash, 'password123'):
    # Correcto
    pass
```

### Cambio de Contraseña

```javascript
async function cambiarPassword() {
  const response = await fetch('/api/usuarios/usuarios/1/cambiar-password', {
    method: 'PUT',
    headers: {
      'Authorization': `Bearer ${token}`,
      'X-CSRFToken': csrfToken
    },
    body: JSON.stringify({
      password_actual: 'old_password',
      password_nuevo: 'new_password'
    })
  });
}
```

---

## Auditoría y Logs

### Registro Automático

Todas las operaciones se registran:
- Usuario que realizó la acción
- Hora exacta
- Tabla y registro afectado
- Resultado (éxito/error)
- Duración en ms
- IP del cliente

### Consultar Logs

```javascript
// Resumen de auditoría
GET /api/configuracion/auditoria/resumen

// Logs filtrados
GET /api/configuracion/auditoria/logs?page=1&accion=LOGIN&resultado=éxito

// Errores
GET /api/configuracion/auditoria/errores?limite=50
```

### Respuesta de Logs

```json
{
  "data": [
    {
      "id": 1,
      "timestamp": "2025-01-20T15:30:45Z",
      "usuario_id": 1,
      "accion": "LOGIN",
      "tabla": "usuarios",
      "resultado": "éxito",
      "duracion_ms": 125,
      "ip_cliente": "192.168.1.100"
    }
  ],
  "total": 100,
  "pages": 5,
  "current_page": 1
}
```

---

## Permisos y Roles

### Roles Disponibles

- **Administrador**: Acceso total
- **Gerente**: Acceso a compras y reportes
- **Usuario**: Acceso limitado
- **Visualizador**: Solo lectura

### Control de Acceso

```python
@bp.route('/admin-only')
@jwt_required()
def admin_only():
    usuario = get_jwt_identity()
    if usuario.rol != 'Administrador':
        return {'error': 'Forbidden'}, 403
    pass
```

---

## Best Practices

### ✅ Hacer

- Usar HTTPS en producción
- Rotar JWT secret regularmente
- Limitar intentos de login
- Registrar todas las acciones
- Validar entrada en backend
- Usar headers CORS restrictivos

### ❌ No Hacer

- Guardar contraseñas en texto plano
- Enviar token en URL
- Confiar solo en validación cliente
- Exponer errores detallados
- Ignorar rate limiting
- Usar SECRET_KEY débil

---

**Documentación de Seguridad**: Diciembre 2025
