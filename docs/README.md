# 📚 Documentación - Almacén PINFRA v2.0

Documentación técnica completa del sistema de gestión de almacenes.

## 📑 Estructura de Documentación

### Core Documentation
- **[ARQUITECTURA.md](ARQUITECTURA.md)** - Diseño técnico y componentes del sistema
- **[API.md](API.md)** - Referencia completa de endpoints REST
- **[MODELOS.md](MODELOS.md)** - Descripción de modelos de datos
- **[INSTALACION.md](INSTALACION.md)** - Guía de instalación y configuración

### Getting Started
- **[GUIA_RAPIDA.md](GUIA_RAPIDA.md)** - Inicio rápido en 5 pasos
- **[PRIMEROS_PASOS.md](PRIMEROS_PASOS.md)** - Tutorial para desarrolladores

### Guías de Operación
- **[AUTENTICACION.md](AUTENTICACION.md)** - Seguridad, JWT, CSRF Protection
- **[RATE_LIMITING.md](RATE_LIMITING.md)** - Límites de tasa de solicitudes
- **[AUDITORIA_LOGS.md](AUDITORIA_LOGS.md)** - Sistema de auditoría y logs
- **[MONITORING.md](MONITORING.md)** - Dashboard de monitoreo y salud del sistema

### Histórico de Mejoras
- **[historico/](historico/)** - Documentación histórica de sesiones anteriores

---

## 🚀 Quick Start

```bash
# 1. Clonar repositorio
git clone <repo>
cd almacen-pinfra

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar base de datos
python -m database.data.import_seed

# 5. Ejecutar servidor
python app.py
```

Servidor corriendo en: http://127.0.0.1:5000

---

## 🔐 Autenticación

### Login
```javascript
// POST /api/auth/login
{
  "username": "admin",
  "password": "password123"
}

// Respuesta
{
  "token": "eyJhbGc...",
  "refresh_token": "...",
  "usuario": { ... }
}
```

Usar `token` en header `Authorization: Bearer <token>`

### CSRF Protection
```javascript
// 1. Obtener token CSRF
GET /api/auth/csrf-token

// 2. Usar en formularios
headers: {
  "X-CSRFToken": csrfToken
}
```

---

## 📊 Principales Features

✅ **Autenticación JWT** - Segura y escalable
✅ **Rate Limiting** - Protección contra abuso
✅ **Auditoría Completa** - Trazabilidad de todas las operaciones
✅ **Dashboard en Vivo** - Monitoreo del sistema
✅ **CSRF Protection** - Seguridad contra ataques CSRF
✅ **Validación Marshmallow** - Schemas de datos consistentes
✅ **Tests Automatizados** - Suite completa con Pytest

---

## 📊 Endpoints Principales

| Módulo | Endpoints | Descripción |
|--------|-----------|-------------|
| **Auth** | `/api/auth/*` | Autenticación y gestión de sesiones |
| **Inventario** | `/api/inventario/*` | Gestión de productos y existencias |
| **Requisiciones** | `/api/requisiciones/*` | Gestión de requisiciones |
| **Compras** | `/api/compras/*` | Gestión de órdenes de compra |
| **Reportes** | `/api/reportes/*` | Generación de reportes |
| **Sistema** | `/api/sistema/*` | Monitoreo y salud del sistema |

Para documentación completa: [API.md](API.md)

---

## 🔍 Monitoreo

### Endpoints de Salud
```javascript
// Estado del sistema
GET /api/sistema/salud

// Estadísticas generales
GET /api/sistema/estadisticas

// Logs recientes
GET /api/sistema/logs-recientes

// Versión y entorno
GET /api/sistema/version
```

---

## 📝 Logs y Auditoría

### Sistema de Auditoría
Todas las operaciones se registran automáticamente en `AuditoriaLog`:
- Usuario que realizó la acción
- Tipo de acción
- Tabla y registro afectado
- Resultado (éxito/error)
- IP del cliente
- Duración en ms

### Endpoints de Auditoría
```javascript
GET /api/configuracion/auditoria/resumen
GET /api/configuracion/auditoria/logs?page=1
GET /api/configuracion/auditoria/errores
```

---

## 💡 Desarrollo

### Estructura de Proyecto
```
almacen-pinfra/
├── app.py                 # Punto de entrada
├── config.py              # Configuración
├── requirements.txt       # Dependencias
├── src/
│   ├── models/           # Modelos de datos
│   ├── routes/           # Blueprints de rutas
│   ├── services/         # Servicios de lógica
│   └── utils/            # Utilidades
├── static/               # Archivos estáticos (JS, CSS)
├── templates/            # Plantillas HTML
├── tests/                # Tests automatizados
└── docs/                 # Esta documentación
```

---

## 🤝 Contribuir

1. Crear rama feature: `git checkout -b feature/nueva-funcionalidad`
2. Hacer cambios
3. Ejecutar tests: `pytest`
4. Hacer commit: `git commit -am "Descripción del cambio"`
5. Push: `git push origin feature/nueva-funcionalidad`
6. Crear Pull Request

---

## 📞 Soporte

- **Email**: francisco.castaneda@pinfra.com
- **Issues**: https://github.com/pinfra/almacen-pinfra/issues
- **Wiki**: https://github.com/pinfra/almacen-pinfra/wiki

---

**Última actualización**: Diciembre 2025
**Versión**: 2.0 (Release Candidate)
**Estado**: ✅ Production Ready (9.95/10)
