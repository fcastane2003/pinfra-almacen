# 📡 API REFERENCE - Almacén PINFRA v2.0

Documentación completa de todos los endpoints REST.

## 📑 Tabla de Contenidos

1. [Autenticación](#autenticación)
2. [Inventario](#inventario)
3. [Requisiciones](#requisiciones)
4. [Compras](#compras)
5. [Reportes](#reportes)
6. [Usuarios](#usuarios)
7. [Sistema](#sistema-monitoreo)
8. [Auditoría](#auditoría)

---

## 🔐 Autenticación

### POST /api/auth/login
Autentica usuario y retorna tokens JWT.

**Headers**: Sin requerimientos adicionales

**Body**:
```json
{
  "username": "admin",
  "password": "password123"
}
```

**Response** (200 OK):
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "usuario": {
    "id": 1,
    "codigo": "ADM001",
    "nombre": "Administrador",
    "username": "admin",
    "rol": "Administrador",
    "email": "admin@pinfra.com"
  }
}
```

**Errors**:
- `400` - Username/password faltantes
- `401` - Credenciales inválidas o usuario inactivo
- `429` - Rate limit alcanzado (5 intentos/min)

---

### POST /api/auth/refresh
Obtiene nuevo access token usando refresh token.

**Headers**:
```
Authorization: Bearer <refresh_token>
```

**Response** (200 OK):
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

### GET /api/auth/csrf-token
Obtiene token CSRF para formularios.

**Headers**: Ninguno

**Response** (200 OK):
```json
{
  "csrf_token": "IjAxODJmMGY0LWU2ODQtNGRhYi1hMzY1LWE2YWI3ZjNiNjI4Yg=="
}
```

---

## 📦 Inventario

### GET /api/inventario/productos
Lista todos los productos con paginación.

**Headers**:
```
Authorization: Bearer <token>
```

**Query Parameters**:
- `page` (int): Número de página (default: 1)
- `per_page` (int): Registros por página (default: 50, max: 1000)
- `categoria` (str): Filtrar por categoría
- `busqueda` (str): Búsqueda en nombre/código

**Response** (200 OK):
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "codigo": "PROD001",
      "nombre": "Producto A",
      "categoria": "Electrónica",
      "cantidad": 100,
      "precio_unitario": 50.00,
      "stock_minimo": 10
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total": 150,
    "pages": 3
  }
}
```

---

### GET /api/inventario/productos/:id
Obtiene detalles de un producto específico.

**Headers**:
```
Authorization: Bearer <token>
```

**Response** (200 OK):
```json
{
  "success": true,
  "data": {
    "id": 1,
    "codigo": "PROD001",
    "nombre": "Producto A",
    "descripcion": "Descripción...",
    "categoria": "Electrónica",
    "cantidad": 100,
    "precio_unitario": 50.00,
    "stock_minimo": 10,
    "stock_maximo": 500,
    "costo_promedio": 40.00,
    "proveedor": { "id": 1, "nombre": "Proveedor A" },
    "creado": "2025-01-15T10:30:00Z",
    "actualizado": "2025-01-20T14:45:00Z"
  }
}
```

---

### POST /api/inventario/productos
Crea nuevo producto (requiere permisos de administrador).

**Headers**:
```
Authorization: Bearer <token>
Content-Type: application/json
X-CSRFToken: <csrf_token>
```

**Body**:
```json
{
  "codigo": "PROD002",
  "nombre": "Nuevo Producto",
  "descripcion": "Descripción del producto",
  "categoria_id": 1,
  "precio_unitario": 75.50,
  "stock_minimo": 5,
  "stock_maximo": 300,
  "proveedor_id": 1
}
```

**Response** (201 Created):
```json
{
  "success": true,
  "data": { "id": 2, "codigo": "PROD002", ... }
}
```

**Errors**:
- `400` - Datos inválidos
- `403` - Sin permisos
- `409` - Código duplicado

---

### PUT /api/inventario/productos/:id
Actualiza producto existente.

**Headers**:
```
Authorization: Bearer <token>
Content-Type: application/json
X-CSRFToken: <csrf_token>
```

**Body**: Campos a actualizar (mismo como POST)

**Response** (200 OK): Producto actualizado

---

## 📋 Requisiciones

### GET /api/requisiciones/requisiciones
Lista requisiciones de compra.

**Query Parameters**:
- `page`, `per_page` - Paginación
- `estado` - Filtrar por estado (PENDIENTE, APROBADA, RECHAZADA)
- `usuario_id` - Filtrar por usuario solicitante

**Response**: Lista paginada de requisiciones

---

### POST /api/requisiciones/requisiciones
Crea nueva requisición.

**Body**:
```json
{
  "descripcion": "Requisición de compra",
  "detalles": [
    {
      "producto_id": 1,
      "cantidad": 50,
      "precio_unitario": 10.00
    }
  ]
}
```

---

### POST /api/requisiciones/requisiciones/:id/aprobar
Aprueba una requisición.

**Headers**:
```
Authorization: Bearer <token>
X-CSRFToken: <csrf_token>
```

**Response**: Requisición aprobada

---

### POST /api/requisiciones/requisiciones/:id/rechazar
Rechaza una requisición.

**Body**:
```json
{
  "motivo": "Stock insuficiente"
}
```

---

## 🛒 Compras

### GET /api/compras/ordenes
Lista órdenes de compra.

**Query Parameters**:
- `page`, `per_page` - Paginación
- `estado` - BORRADOR, ENVIADA, RECIBIDA, CANCELADA
- `proveedor_id` - Filtrar por proveedor

---

### POST /api/compras/ordenes
Crea nueva orden de compra.

**Body**:
```json
{
  "proveedor_id": 1,
  "fecha_entrega_esperada": "2025-02-15",
  "detalles": [
    {
      "producto_id": 1,
      "cantidad": 100,
      "precio_unitario": 25.00
    }
  ]
}
```

---

### PUT /api/compras/ordenes/:id
Actualiza orden de compra.

---

### DELETE /api/compras/ordenes/:id
Cancela orden de compra.

---

## 📊 Reportes

### GET /api/reportes/inventario
Reporte de estado del inventario.

**Query Parameters**:
- `formato` - json, pdf, excel

**Response**:
```json
{
  "total_productos": 150,
  "valor_total": 50000.00,
  "cantidad_total": 5000,
  "productos_bajo_stock": 5,
  "resumen_por_categoria": [...]
}
```

---

### GET /api/reportes/movimientos
Reporte de movimientos de inventario.

**Query Parameters**:
- `fecha_inicio` - ISO 8601 date
- `fecha_fin` - ISO 8601 date
- `tipo` - ENTRADA, SALIDA, AJUSTE

---

## 👥 Usuarios

### GET /api/usuarios/usuarios
Lista usuarios del sistema.

**Query Parameters**:
- `page`, `per_page` - Paginación
- `activos_solo` - true/false

---

### POST /api/usuarios/usuarios
Crea nuevo usuario.

**Body**:
```json
{
  "codigo": "USU001",
  "nombre": "Juan Pérez",
  "username": "jperez",
  "email": "jperez@pinfra.com",
  "rol_id": 1,
  "departamento": "Compras"
}
```

---

### PUT /api/usuarios/usuarios/:id
Actualiza usuario.

---

### PUT /api/usuarios/usuarios/:id/cambiar-password
Cambia contraseña del usuario.

**Body**:
```json
{
  "password_actual": "old_password",
  "password_nuevo": "new_password"
}
```

---

## 🖥️ Sistema (Monitoreo)

### GET /api/sistema/salud
Estado de salud del sistema.

**Response**:
```json
{
  "status": "SALUDABLE",
  "uptime": "10d 5h 30m",
  "database": "connected",
  "total_records": 15000,
  "errores_recientes": 0
}
```

---

### GET /api/sistema/estadisticas
Estadísticas generales del sistema.

**Response**:
```json
{
  "usuarios": 45,
  "productos": 150,
  "requisiciones": 320,
  "ordenes_compra": 89,
  "acciones_registradas": 45000,
  "top_acciones": [
    { "accion": "LOGIN", "cantidad": 12000 },
    { "accion": "PRODUCTO_CONSULTADO", "cantidad": 8500 }
  ]
}
```

---

### GET /api/sistema/logs-recientes
Logs de auditoría recientes.

**Query Parameters**:
- `limite` - Número de logs (default: 20)

**Response**:
```json
{
  "logs": [
    {
      "timestamp": "2025-01-20T15:30:45Z",
      "usuario": "admin",
      "accion": "PRODUCTO_ACTUALIZADO",
      "tabla": "productos",
      "resultado": "éxito",
      "duracion_ms": 145
    }
  ]
}
```

---

### GET /api/sistema/version
Versión del sistema.

**Response**:
```json
{
  "version": "2.0",
  "build": "20250120",
  "environment": "production",
  "python": "3.11.2"
}
```

---

## 📝 Auditoría

### GET /api/configuracion/auditoria/resumen
Resumen de auditoría.

**Response**:
```json
{
  "total_logs": 45000,
  "errores": 5,
  "usuarios_unicos": 45,
  "top_usuarios": [...]
}
```

---

### GET /api/configuracion/auditoria/logs
Logs de auditoría paginados.

**Query Parameters**:
- `page`, `per_page` - Paginación
- `accion` - Filtrar por acción
- `resultado` - éxito, error

---

### GET /api/configuracion/auditoria/errores
Errores registrados.

**Query Parameters**:
- `limite` - Número de errores (default: 50)

---

## 🔒 Headers Requeridos

### Autenticación
```
Authorization: Bearer <jwt_token>
```

### CSRF Protection
```
X-CSRFToken: <csrf_token>
```

### Contenido
```
Content-Type: application/json
```

---

## 📊 Códigos de Respuesta

| Código | Significado |
|--------|-------------|
| `200` | OK - Solicitud exitosa |
| `201` | Created - Recurso creado |
| `400` | Bad Request - Datos inválidos |
| `401` | Unauthorized - Sin autenticación |
| `403` | Forbidden - Sin permisos |
| `404` | Not Found - Recurso no existe |
| `409` | Conflict - Duplicado/Conflicto |
| `429` | Too Many Requests - Rate limit |
| `500` | Internal Server Error |

---

**Documentación API**: Diciembre 2025
**Total Endpoints**: 60+
**Módulos**: 14 blueprints
