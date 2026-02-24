# ⚡ REFERENCIA RÁPIDA - MÓDULO CONFIGURACIÓN

## 🚀 INICIO RÁPIDO (2 minutos)

### Terminal 1: Iniciar servidor
```powershell
cd C:\Users\francisco.castaneda\almacen-pinfra
python app.py
```

Espera a ver: `Running on http://127.0.0.1:5000`

### Terminal 2: Ejecutar pruebas
```powershell
cd C:\Users\francisco.castaneda\almacen-pinfra
python test_configuracion_manual.py
```

Espera a ver: `✅ Todas las pruebas pasaron exitosamente!`

---

## 📌 ENDPOINTS DISPONIBLES

### Gestión de Respaldos
```
POST   /api/configuracion/respaldar       Crear respaldo en servidor
POST   /api/configuracion/respaldo        Descargar respaldo (archivo)
POST   /api/configuracion/restaurar       Restaurar desde respaldo
```

### Mantenimiento
```
DELETE /api/configuracion/cache           Limpiar caché
POST   /api/configuracion/optimizar       Optimizar BD (VACUUM)
POST   /api/configuracion/indices         Regenerar índices
```

### Información
```
GET    /api/configuracion/info-sistema    Información del sistema
GET    /api/configuracion/configuraciones Obtener configuraciones
PUT    /api/configuracion/configuraciones/<key> Actualizar config
GET    /api/configuracion/integraciones   Estado de integraciones
```

### Auditoría
```
GET    /api/configuracion/logs            Obtener logs paginados
DELETE /api/configuracion/logs            Limpiar logs >7 días
GET    /api/configuracion/auditoria/resumen    Resumen auditoría
GET    /api/configuracion/auditoria/logs       Logs detallados
GET    /api/configuracion/auditoria/errores    Errores registrados
```

---

## 🔑 HEADER REQUERIDO

Todos los endpoints requieren:
```
Authorization: Bearer <JWT_TOKEN>
```

### Obtener token:
```bash
curl -X POST "http://127.0.0.1:5000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"password123"}'
```

---

## 📊 RESPUESTAS TÍPICAS

### Info Sistema (200 OK)
```json
{
  "nombre_empresa": "PINFRA",
  "version": "2.0.0",
  "ambiente": "development",
  "base_datos": "SQLite"
}
```

### Logs (200 OK)
```json
{
  "data": [...],
  "total": 15,
  "pages": 3
}
```

### Respaldo (200 OK)
```json
{
  "ruta": "./instance/backups/almacen_backup_20260112_190000.db",
  "tamaño": 1048576,
  "timestamp": "2026-01-12T19:00:00.123456"
}
```

### Errores (4xx, 5xx)
```json
{"error": "Descripción del error"}
```

---

## ⚠️ ERRORES COMUNES

| Error | Causa | Solución |
|-------|-------|----------|
| Connection refused | Servidor no corre | `python app.py` |
| Missing Authorization | Token faltante | Añadir header |
| Unauthorized (401) | Token inválido | Obtener nuevo token |
| Forbidden (403) | No es admin | Usar cuenta admin |
| Not Found (404) | Endpoint incorrecto | Ver lista arriba |

---

## 🔍 VERIFICACIONES RÁPIDAS

### ¿Está el servidor corriendo?
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/configuracion/info-sistema" `
    -Headers @{"Authorization"="Bearer YOUR_TOKEN"} | ConvertTo-Json
```

### ¿Qué modelos existen?
```python
from app import app, db
from src.models.auditoria import Auditoria, AuditoriaLog, ConfiguracionSistema

# Ver todas las tablas
print(db.metadata.tables.keys())
```

### ¿Cuántos logs hay?
```bash
curl "http://127.0.0.1:5000/api/configuracion/logs?page=1&per_page=1" \
  -H "Authorization: Bearer $TOKEN" | jq '.total'
```

---

## 📁 UBICACIONES DE ARCHIVOS

| Componente | Ubicación |
|-----------|-----------|
| Rutas API | `src/routes/configuracion.py` |
| Modelos BD | `src/models/auditoria.py` |
| Template | `templates/modules/configuracion.html` |
| JavaScript | `static/js/configuracion.js` |
| BD | `instance/almacen.db` |
| Respaldos | `instance/backups/` |
| Logs App | `logs/` |

---

## 🎯 TAREAS COMUNES

### Crear un respaldo
```bash
curl -X POST "http://127.0.0.1:5000/api/configuracion/respaldar" \
  -H "Authorization: Bearer $TOKEN"
```

### Limpiar caché
```bash
curl -X DELETE "http://127.0.0.1:5000/api/configuracion/cache" \
  -H "Authorization: Bearer $TOKEN"
```

### Optimizar base de datos
```bash
curl -X POST "http://127.0.0.1:5000/api/configuracion/optimizar" \
  -H "Authorization: Bearer $TOKEN"
```

### Ver últimos logs (5)
```bash
curl "http://127.0.0.1:5000/api/configuracion/logs?page=1&per_page=5" \
  -H "Authorization: Bearer $TOKEN" | jq '.data'
```

### Regenerar índices
```bash
curl -X POST "http://127.0.0.1:5000/api/configuracion/indices" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📚 DOCUMENTACIÓN COMPLETA

- **Análisis Técnico**: `REPORTE_AUDITORIA_CONFIGURACION_COMPLETA.md`
- **Guía de Validación**: `GUIA_VALIDACION_CONFIGURACION.md`
- **Script de Pruebas**: `test_configuracion_manual.py`
- **Resumen Ejecutivo**: `RESUMEN_EJECUTIVO_FINAL.md`

---

## ✅ ESTADO ACTUAL

| Aspecto | Status |
|---------|--------|
| Gestión Respaldos | ✅ Operacional |
| Mantenimiento | ✅ Operacional |
| Información | ✅ Operacional |
| Auditoría | ✅ Operacional |
| **MÓDULO TOTAL** | **✅ LISTO** |

---

**Última actualización**: 12 de Enero de 2026  
**Versión**: 2.0.0
