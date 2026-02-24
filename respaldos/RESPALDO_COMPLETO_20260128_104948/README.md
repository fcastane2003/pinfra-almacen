# 🏭 Almacén PINFRA v2.0

**Sistema de Gestión de Inventario - Versión 2.0 Rediseñada**

## 📋 Descripción

Sistema completo de gestión de inventario para almacén corporativo con:
- ✅ Autenticación JWT
- ✅ Control de acceso por roles
- ✅ Gestión de inventario con PEPS/FIFO
- ✅ Workflow de requisiciones (5 estados)
- ✅ Generación de reportes PDF
- ✅ Interfaz responsiva con branding corporativo

## 🚀 Inicio Rápido

### Requisitos
- Python 3.9+
- Windows 11 (sin permisos admin necesarios)

### Instalación

1. **Clonar/Descargar proyecto**
```bash
cd SISTEMA-PINFRA
```

2. **Crear ambiente virtual**
```bash
python -m venv venv
venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
```bash
copy .env.example .env
# Editar .env si es necesario (por defecto funciona bien)
```

5. **Inicializar base de datos**
```bash
python -c "from app import create_app; from database.init_data import init_db_data; app = create_app(); init_db_data(app)"
```

6. **Ejecutar aplicación**
```bash
python app.py
```

La aplicación estará disponible en: **http://localhost:5000**

## 🔐 Credenciales por Defecto

```
Usuario: admin
Contraseña: admin123
```

Otros usuarios (desde CSV):
- Username = código en minúsculas (ej: us-01)
- Contraseña: 123456

## 📁 Estructura del Proyecto

```
SISTEMA-PINFRA/
├── app.py                  # Aplicación principal (factory)
├── config.py              # Configuración
├── requirements.txt       # Dependencias
├── .env.example          # Variables de entorno
│
├── src/
│   ├── models/           # Modelos SQLAlchemy (23 tablas)
│   ├── routes/           # Blueprints y endpoints
│   ├── services/         # Lógica de negocio
│   ├── utils/            # Utilidades y helpers
│   └── middleware/       # Middleware personalizado
│
├── templates/            # Templates Jinja2 HTML
├── static/              # Archivos estáticos
│   ├── css/             # Estilos corporativos
│   ├── js/              # JavaScript client
│   └── img/             # Logo, favicon, imágenes
│
├── database/
│   ├── almacen.db       # SQLite (se crea automáticamente)
│   └── init_data.py     # Script de inicialización
│
└── docs/               # Documentación
```

## 🔑 Funcionalidades Principales

### 1. Autenticación
- Login con JWT
- Tokens con expiración (8 horas)
- Refresh tokens (30 días)
- Bloqueo temporal tras intentos fallidos

### 2. Gestión de Inventario
- CRUD de productos (74 artículos predefinidos)
- Sistema de lotes (PEPS/FIFO)
- Kardex (historial de movimientos)
- Alertas de stock bajo/alto

### 3. Requisiciones
- 5 estados: Borrador → Pendiente → Validada → Aprobada → Completada
- Workflow de aprobación por rol
- Aplicación automática de PEPS
- Generación de comprobantes

### 4. Reportes
- Kardex por producto
- Stock actual vs mínimo
- Cumplimiento de requisiciones
- Valor total de inventario

## 🗄️ Base de Datos

### Tablas Principales (23)

**Usuarios & Seguridad:**
- roles
- usuarios
- roles_privilegios
- sesiones

**Inventario:**
- productos
- lotes (PEPS)
- movimientos_inventario
- ubicaciones

**Requisiciones:**
- requisiciones
- requisiciones_detalle
- requisiciones_estados
- entregas

**Compras:**
- proveedores
- ordenes_compra
- facturas

**Sistema:**
- auditoria
- config_sistema

## 🎨 Branding Corporativo

### Colores PINFRA
- **Azul Oscuro**: #003366 (headers, títulos)
- **Azul Medio**: #0066CC (botones, links)
- **Azul Claro**: #3399FF (hover, accents)

### Elementos Visuales
- Logo en headers y login
- Favicon en pestaña navegador
- Fondo personalizado en login
- Interfaz responsiva

## 📊 Modelos de Datos

### Usuarios
```
- ID, Código (US-01, ADMIN-001)
- Nombre, Email, Username
- Rol (5 roles definidos)
- Área, Turno
- Último login, Intentos fallidos
```

### Productos
```
- SKU (PROD-001 a PROD-074)
- Nombre, Descripción
- Marca, Categoría, Unidad
- Stock actual/mínimo/máximo
- Costo promedio y unitario
```

### Lotes (PEPS)
```
- Código único (LOTE-YYYYMM-###)
- Producto, Cantidad disponible
- Costo unitario (para PEPS)
- Fecha entrada/vencimiento
- Ubicación física
```

### Requisiciones
```
- Número único (REQ-YYYYMMDD-###)
- Solicitante → Supervisor → Coordinador → Almacén
- 5 Estados con historial
- Detalles (productos + cantidades)
- Entrega con firma
```

## 🔄 Flujo PEPS (Primero Entra, Primero Sale)

Cuando se surtea una requisición:
1. Sistema obtiene lotes del producto ordenados por fecha entrada (más antiguos primero)
2. Aplica PEPS: toma del lote más antiguo primero
3. Registra movimiento con costo del lote
4. Disminuye cantidad disponible del lote
5. Actualiza stock del producto
6. Mantiene historial en kardex

## 🛡️ Seguridad

### Phase 2 Completado ✅
- Contraseñas hasheadas con bcrypt (rounds=12)
- Autenticación 2FA TOTP (Time-based One-Time Password)
- Validación JWT en cada request
- RBAC (Role-Based Access Control) con 6 roles
- CORS habilitado
- Auditoría de cambios con PII masking (14 field types)
- Prevención de inyección SQL (SQLAlchemy)
- Encriptación de datos sensibles (email, teléfono, cédula, firma digital)
- Protección contra brute force (5 intentos = 1 hora de lockout)

### Phase 3 - Advanced Rate Limiting ✅
- **Rate Limiting Avanzado** por endpoint con ventanas deslizantes
- **DDoS Protection** multi-capa:
  - Detección de flood (>100 req/segundo)
  - Detección de scanning (>20 endpoints en 10s)
  - Detección de payload grande (>100MB)
  - Bloqueo automático de IPs por 15-30 minutos
- **Traffic Analysis** en tiempo real
  - Tracking de tiempos de respuesta
  - Detección de anomalías
  - Error rate monitoring
- **API Gateway** centralizado
- **9 Endpoints de Administración** para monitoreo y control

## 📝 API Endpoints

### Autenticación
- `POST /api/auth/login` - Iniciar sesión
- `POST /api/auth/2fa-login-verify` - Verificar 2FA
- `POST /api/auth/refresh` - Refrescar token
- `POST /api/auth/logout` - Cerrar sesión
- `GET /api/auth/me` - Obtener usuario actual

### Inventario
- `GET /api/productos` - Listar productos
- `POST /api/productos` - Crear producto
- `GET /api/kardex/{id}` - Historial de movimientos

### Requisiciones
- `GET /api/requisiciones` - Listar requisiciones
- `POST /api/requisiciones` - Crear requisición
- `PUT /api/requisiciones/{id}/validar` - Validar
- `PUT /api/requisiciones/{id}/aprobar` - Aprobar
- `PUT /api/requisiciones/{id}/entregar` - Entregar

### API Gateway (Admin) - Phase 3 ✅
- `GET /api/gateway/health` - Health check (sin autenticación)
- `GET /api/gateway/status` - Estado del gateway
- `GET /api/gateway/rate-limit/endpoints` - Listar límites configurados
- `POST /api/gateway/rate-limit/configure` - Configurar límites
- `GET /api/gateway/ddos/blocked-ips` - Ver IPs bloqueadas
- `POST /api/gateway/ddos/unblock-ip` - Desbloquear IP manual
- `GET /api/gateway/traffic/stats` - Estadísticas de tráfico
- `GET /api/gateway/traffic/anomalies` - Detectar anomalías
- `GET /api/gateway/threat/level` - Nivel de amenaza por IP

## 🧪 Testing

(Estructura lista, tests a implementar)

```bash
pytest tests/ -v --cov
```

## 📚 Documentación

Ver archivos en carpeta `docs/`:
- `manual_usuario.md` - Guía del usuario
- `guia_tecnica.md` - Documentación técnica
- Diagramas de arquitectura y flujos

## 🐛 Troubleshooting

**Error: Base de datos no se crea**
- Asegurar que carpeta `database/` existe
- Ejecutar: `mkdir database`

**Error: Módulos no encontrados**
- Activar ambiente virtual: `venv\Scripts\activate`
- Reinstalar dependencias: `pip install -r requirements.txt`

**Error: Puerto 5000 en uso**
- Cambiar puerto en `app.py`: `app.run(port=5001)`

## 🚀 Roadmap

### ✅ Phase 1 - Completado
- Sistema base con login/logout
- Gestión de inventario (CRUD)
- Workflow de requisiciones
- Reportes básicos

### ✅ Phase 2 - Completado
- Autenticación 2FA TOTP
- Encriptación de datos sensibles
- Auditoría con PII masking
- Suite de tests (10/10 pasando)

### ✅ Phase 3 Option 1 - Completado
- Advanced Rate Limiting por endpoint
- DDoS Protection multi-capa
- Traffic Analysis y anomaly detection
- API Gateway con middlewares
- Admin management endpoints (9 total)
- Test suite (14/14 pasando)

### ⏳ Phase 3 Options 2-4 (Pendientes)
- [ ] **Option 2**: Monitoring & Real-time Alerts (30-40 min)
- [ ] **Option 3**: Compliance & Audit Reports (25-35 min)
- [ ] **Option 4**: Encryption at Rest (30-45 min)

### ⏳ Phase 4+ (Futuros)
- [ ] Dashboard en tiempo real con WebSockets
- [ ] Machine Learning para detección de anomalías
- [ ] Redis backend para distribuir rate limiting
- [ ] Integración con sistemas de alertas externos
- [ ] Tests de carga y performance
- [ ] Documentación API con Swagger

## 📞 Soporte

Para reportar issues o sugerencias, contactar a:
- Email: admin@pinfra.com

---

**Almacén PINFRA v2.0** © 2024 - Sistema de Gestión de Inventario
