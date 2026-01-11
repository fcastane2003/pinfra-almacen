# REFERENCIA RÁPIDA: NUEVOS ENDPOINTS (TASK 6 & 7)

---

## TASK 6: AUDITORÍA (8 endpoints)

### 1️⃣ Obtener Historial de Requisición
```
GET /api/auditoria/requisiciones/{id}?limite=50
Authorization: Bearer {token}

Parámetros:
  - id: ID de la requisición (path)
  - limite: Máximo de registros (query, default=50)

Respuesta 200:
{
  "requisicion_id": 123,
  "total": 5,
  "historial": [
    {
      "id": 1000,
      "timestamp": "2026-01-10T12:33:45",
      "usuario": "john.doe",
      "accion": "CREATE",
      "descripcion": "Requisición creada",
      "resultado": "SUCCESS"
    },
    {
      "id": 1001,
      "timestamp": "2026-01-10T13:15:20",
      "usuario": "carlos.supervisor",
      "accion": "UPDATE",
      "descripcion": "Estado: Pendiente → Aprobada",
      "resultado": "SUCCESS"
    }
  ]
}

Errores:
  403: Usuario no autorizado
  404: Requisición no encontrada
```

### 2️⃣ Obtener Historial de Orden Compra
```
GET /api/auditoria/ordenes/{id}?limite=50
Authorization: Bearer {token}

(Mismo formato que requisición)
```

### 3️⃣ Obtener Historial de Factura
```
GET /api/auditoria/facturas/{id}?limite=50
Authorization: Bearer {token}

(Mismo formato que requisición)
```

### 4️⃣ Obtener Acciones de Usuario
```
GET /api/auditoria/usuario/{usuario_id}?tabla=requisiciones&limite=100
Authorization: Bearer {token}

Parámetros:
  - usuario_id: ID del usuario (path)
  - tabla: Filtrar por tabla (query, opcional)
  - limite: Máximo de registros (query, default=100)

Respuesta 200:
{
  "usuario_id": 42,
  "usuario_nombre": "john.doe",
  "total": 25,
  "acciones": [
    {
      "id": 1050,
      "timestamp": "2026-01-10T14:20:30",
      "accion": "UPDATE",
      "tabla": "requisiciones",
      "registro_id": 456,
      "descripcion": "Requisición #456 actualizada",
      "resultado": "SUCCESS"
    }
  ]
}

Errores:
  403: Usuario no autorizado
  404: Usuario no encontrado
```

### 5️⃣ Cambios en Tabla
```
GET /api/auditoria/tabla/{nombre}?limite=100
Authorization: Bearer {token}

Parámetros:
  - nombre: Nombre de tabla (path)
    Valores válidos: requisiciones, ordenes_compra, facturas, etc.
  - limite: Máximo de registros (query, default=100)

Respuesta 200:
{
  "tabla": "requisiciones",
  "total": 150,
  "cambios": [
    {
      "id": 1100,
      "timestamp": "2026-01-10T15:45:10",
      "usuario": "admin",
      "accion": "UPDATE",
      "registro_id": 789,
      "descripcion": "Cambio de estado",
      "resultado": "SUCCESS"
    }
  ]
}

Errores:
  403: Acceso denegado
  400: Tabla inválida
```

### 6️⃣ Cambios por Rango de Fechas
```
GET /api/auditoria/rango-fechas?fecha_inicio=2026-01-01&fecha_fin=2026-01-10&limite=200
Authorization: Bearer {token}

Parámetros:
  - fecha_inicio: YYYY-MM-DD (query)
  - fecha_fin: YYYY-MM-DD (query)
  - limite: Máximo de registros (query, default=200)

Respuesta 200:
{
  "fecha_inicio": "2026-01-01",
  "fecha_fin": "2026-01-10",
  "total": 342,
  "cambios": [
    {
      "id": 1200,
      "timestamp": "2026-01-05T10:20:30",
      "usuario": "supervisora.maria",
      "accion": "CREATE",
      "tabla": "ordenes_compra",
      "registro_id": 555,
      "resultado": "SUCCESS"
    }
  ]
}

Errores:
  400: Formato de fecha inválido
  403: Acceso denegado
```

### 7️⃣ Estadísticas de Auditoría
```
GET /api/auditoria/estadisticas?dias=30
Authorization: Bearer {token}

Parámetros:
  - dias: Últimos N días (query, default=30)

Respuesta 200:
{
  "periodo": "Últimos 30 días",
  "fecha_inicio": "2025-12-11",
  "fecha_fin": "2026-01-10",
  "estadisticas": {
    "total_cambios": 1523,
    "total_usuarios": 12,
    "total_errores": 3,
    "acciones": {
      "CREATE": 342,
      "UPDATE": 998,
      "DELETE": 45,
      "LOGIN": 138
    },
    "tablas_modificadas": {
      "requisiciones": 450,
      "ordenes_compra": 380,
      "facturas": 256,
      "inventario": 437
    },
    "tasa_exito": "99.8%"
  }
}

Errores:
  403: Acceso denegado
```

### 8️⃣ Errores Recientes
```
GET /api/auditoria/errores?limite=20
Authorization: Bearer {token}

Parámetros:
  - limite: Máximo de registros (query, default=20)

Respuesta 200:
{
  "total": 3,
  "errores": [
    {
      "id": 2001,
      "timestamp": "2026-01-10T11:30:45",
      "usuario": "user.test",
      "accion": "UPDATE",
      "tabla": "requisiciones",
      "registro_id": 999,
      "descripcion": "Error: Stock insuficiente",
      "resultado": "ERROR",
      "mensaje_error": "Cannot reduce stock below zero"
    }
  ]
}

Errores:
  403: Acceso denegado
```

---

## TASK 7: CONTROL DE ACCESO (6 endpoints)

### 1️⃣ Obtener Permisos del Usuario Actual
```
GET /api/acceso/permisos
Authorization: Bearer {token}

Respuesta 200:
{
  "usuario_id": 42,
  "usuario": "john.doe",
  "email": "john.doe@pinfra.com",
  "rol": "Supervisor",
  "area": "Logística",
  "permisos": {
    "requisiciones": "por_area",
    "ordenes_compra": "por_area",
    "facturas": "por_area",
    "proveedores": "todos",
    "productos": "todos"
  },
  "nivel_acceso": 800
}

Errores:
  401: Token inválido
  404: Usuario no encontrado
```

### 2️⃣ Obtener Permisos de Otro Usuario (Admin only)
```
GET /api/acceso/permisos/{usuario_id}
Authorization: Bearer {admin_token}

Parámetros:
  - usuario_id: ID del usuario a consultar (path)

Respuesta 200:
{
  "usuario_id": 15,
  "usuario": "almacen.carlos",
  "rol": "Almacenero",
  "area": "Almacén General",
  "permisos": {
    "requisiciones": "propias",
    "ordenes_compra": "entrega_recepcion",
    "facturas": "recepcion",
    "proveedores": "limitado",
    "productos": "asignados"
  },
  "nivel_acceso": 400
}

Errores:
  403: No es admin
  404: Usuario no encontrado
```

### 3️⃣ Listar Áreas Accesibles
```
GET /api/acceso/areas-accesibles
Authorization: Bearer {token}

Respuesta 200:
{
  "usuario": "john.doe",
  "total": 3,
  "areas": [
    {
      "id": 2,
      "nombre": "Logística",
      "descripcion": "Área de logística y distribución",
      "responsable": "Carlos López"
    },
    {
      "id": 5,
      "nombre": "Almacén",
      "descripcion": "Almacén principal",
      "responsable": "María García"
    }
  ]
}

Errores:
  401: Token inválido
```

### 4️⃣ Listar Productos Accesibles
```
GET /api/acceso/productos-accesibles?pagina=1&limite=20
Authorization: Bearer {token}

Parámetros:
  - pagina: Número de página (query, default=1)
  - limite: Registros por página (query, default=20)

Respuesta 200:
{
  "usuario": "john.doe",
  "total": 150,
  "pagina": 1,
  "limite": 20,
  "productos": [
    {
      "id": 1,
      "codigo": "PROD-001",
      "nombre": "Cinta Adhesiva 12mm",
      "categoria": "Limpieza",
      "cantidad_actual": 500,
      "estado": "activo"
    },
    {
      "id": 3,
      "codigo": "PROD-003",
      "nombre": "Escoba Plástica",
      "categoria": "Limpieza",
      "cantidad_actual": 250,
      "estado": "activo"
    }
  ]
}

Errores:
  401: Token inválido
  400: Parámetros inválidos
```

### 5️⃣ Listar Proveedores Accesibles
```
GET /api/acceso/proveedores-accesibles?pagina=1&limite=20
Authorization: Bearer {token}

Parámetros:
  - pagina: Número de página (query, default=1)
  - limite: Registros por página (query, default=20)

Respuesta 200:
{
  "usuario": "john.doe",
  "total": 25,
  "pagina": 1,
  "proveedores": [
    {
      "id": 1,
      "codigo": "PROV-001",
      "nombre": "SupplyGo Inc",
      "contacto": "ventas@suppligo.com",
      "activo": true,
      "calificacion": 4.8
    },
    {
      "id": 5,
      "codigo": "PROV-005",
      "nombre": "CleanPro Solutions",
      "contacto": "info@cleanpro.com",
      "activo": true,
      "calificacion": 4.5
    }
  ]
}

Errores:
  401: Token inválido
  400: Parámetros inválidos
```

### 6️⃣ Validar Acceso a Recurso
```
GET /api/acceso/validar/{tipo}/{id}
Authorization: Bearer {token}

Parámetros:
  - tipo: Tipo de recurso (path)
    Valores válidos: requisicion, orden_compra, factura, proveedor, producto
  - id: ID del recurso (path)

Respuesta 200 (Acceso Permitido):
{
  "puede_acceder": true,
  "recurso_tipo": "requisicion",
  "recurso_id": 123,
  "usuario": "john.doe",
  "rol": "Supervisor",
  "razon": "Requisición en área autorizada (Logística)"
}

Respuesta 200 (Acceso Denegado):
{
  "puede_acceder": false,
  "recurso_tipo": "requisicion",
  "recurso_id": 999,
  "usuario": "john.doe",
  "rol": "Supervisor",
  "razon": "Requisición en área no autorizada (Mantenimiento)"
}

Errores:
  401: Token inválido
  400: Tipo de recurso inválido
  404: Recurso no encontrado
```

### 7️⃣ Estadísticas de Acceso
```
GET /api/acceso/estadisticas
Authorization: Bearer {token}

Respuesta 200:
{
  "usuario": "john.doe",
  "rol": "Supervisor",
  "area": "Logística",
  "estadisticas": {
    "requisiciones_accesibles": 150,
    "ordenes_compra_accesibles": 85,
    "facturas_accesibles": 60,
    "proveedores_accesibles": 25,
    "productos_accesibles": 500,
    "areas_accesibles": 3,
    "total_recursos": 823,
    "último_acceso": "2026-01-10T14:30:00"
  }
}

Errores:
  401: Token inválido
```

---

## 🔐 AUTENTICACIÓN

Todos los endpoints requieren autenticación JWT:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Obtener Token**:
```
POST /api/auth/login
Content-Type: application/json

{
  "username": "john.doe",
  "password": "password123"
}

Respuesta 200:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "usuario_id": 42,
  "usuario": "john.doe",
  "rol": "Supervisor"
}
```

---

## 📋 CÓDIGOS DE ERROR COMUNES

| Código | Significado | Causa |
|--------|-----------|-------|
| 400 | Bad Request | Parámetros inválidos o faltantes |
| 401 | Unauthorized | Token faltante o inválido |
| 403 | Forbidden | Usuario sin permiso |
| 404 | Not Found | Recurso no encontrado |
| 500 | Server Error | Error interno del servidor |

---

## 💡 EJEMPLOS CON CURL

### Obtener Historial de Requisición
```bash
curl -X GET "http://localhost:5000/api/auditoria/requisiciones/123?limite=50" \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json"
```

### Validar Acceso a Requisición
```bash
curl -X GET "http://localhost:5000/api/acceso/validar/requisicion/123" \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json"
```

### Obtener Permisos del Usuario
```bash
curl -X GET "http://localhost:5000/api/acceso/permisos" \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json"
```

### Listar Productos Accesibles
```bash
curl -X GET "http://localhost:5000/api/acceso/productos-accesibles?pagina=1&limite=20" \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json"
```

---

**Última Actualización**: 10 Enero 2026  
**Versión de API**: 2.0  
**Estado**: ✅ Producción
