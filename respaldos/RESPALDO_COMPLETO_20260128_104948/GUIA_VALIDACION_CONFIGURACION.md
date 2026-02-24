# 🔧 GUÍA COMPLETA DE VALIDACIÓN - MÓDULO CONFIGURACIÓN & MANTENIMIENTO

## 📋 RESUMEN RÁPIDO

| Tarea | Estado | Completada |
|-------|--------|-----------|
| ✅ Análisis de código | Terminado | Sí |
| ✅ Verificación de endpoints | Terminado | Sí |
| ✅ Creación de script de prueba | Terminado | Sí |
| ⏳ Ejecutar pruebas | Listo | Próximo paso |

---

## 🚀 INSTRUCCIONES DE EJECUCIÓN

### Paso 1: Asegurarse de que el servidor esté corriendo

**En PowerShell o Terminal:**

```powershell
# Terminar cualquier Python anterior
taskkill /F /IM python.exe 2>$null

# Iniciar el servidor
cd C:\Users\francisco.castaneda\almacen-pinfra
python app.py
```

**Espera a ver esto:**
```
[OK] Base de datos inicializada correctamente
[OK] Blueprints registrados
 * Running on http://127.0.0.1:5000
```

### Paso 2: En otra ventana PowerShell/Terminal

```powershell
cd C:\Users\francisco.castaneda\almacen-pinfra

# Opción A: Ejecutar pruebas automatizadas
python test_configuracion_manual.py

# Opción B: Pruebas con curl (si curl está disponible)
# Ver sección de pruebas manuales abajo
```

### Paso 3: Interpretar resultados

Si ves:
```
✅ Todas las pruebas pasaron exitosamente! ✨
El módulo de Configuración & Mantenimiento está completamente operacional.
```

**→ Éxito completo** ✅

Si ves errores:
```
❌ No se pudo obtener token de autenticación
```

**→ Ver sección de troubleshooting abajo** 🔴

---

## 📊 QUÉ SE ESTÁ PROBANDO

### Módulo 1: Gestión de Respaldos
```
✅ GET /api/configuracion/info-sistema
   Verifica: Servidor responde, BD conectada

✅ POST /api/configuracion/respaldar
   Verifica: Crea archivo de respaldo en ./instance/backups/

✅ [POST /api/configuracion/respaldo - No ejecutado]
   Verifica: Descarga respaldo como archivo (requiere navegador)
```

### Módulo 2: Mantenimiento del Sistema
```
✅ DELETE /api/configuracion/cache
   Verifica: Limpia caché del sistema correctamente

✅ POST /api/configuracion/optimizar
   Verifica: VACUUM y ANALYZE en SQLite

✅ POST /api/configuracion/indices
   Verifica: Regenera índices de BD
```

### Módulo 3: Información del Sistema
```
✅ GET /api/configuracion/info-sistema
   Verifica: Retorna PINFRA v2.0 en SQLite

✅ GET /api/configuracion/configuraciones
   Verifica: Obtiene configuraciones del sistema

✅ GET /api/configuracion/integraciones
   Verifica: Estado de componentes (BD, Auth)
```

### Módulo 4: Registro de Actividades
```
✅ GET /api/configuracion/logs
   Verifica: Retorna logs paginados + demo data

✅ GET /api/configuracion/auditoria/resumen
   Verifica: Total logs y conteo de errores

✅ GET /api/configuracion/auditoria/logs
   Verifica: Logs detallados con filtros

✅ DELETE /api/configuracion/logs (No ejecutado en script)
   Verifica: Limpia logs >7 días
```

---

## 🐛 TROUBLESHOOTING

### Error: "No se pudo conectar a http://127.0.0.1:5000"

**Causa**: El servidor no está corriendo

**Solución**:
```powershell
# Verificar que Python está instalado
python --version

# Navegar a carpeta del proyecto
cd C:\Users\francisco.castaneda\almacen-pinfra

# Ejecutar servidor
python app.py

# Esperar hasta que veas: "Running on http://127.0.0.1:5000"
```

### Error: "No se pudo obtener token de autenticación"

**Causa**: Las credenciales o endpoint de login no funcionan

**Solución Rápida**:
1. Verificar que usuario admin existe en BD
2. Verificar que endpoint `/api/auth/login` está registrado
3. Intentar con credenciales correctas

**Verificar manualmente**:
```powershell
# En PowerShell
$body = @{
    email = "admin@example.com"
    password = "password123"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:5000/api/auth/login" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

Si funciona, verás:
```
access_token : eyJ0eXAiOiJKV1QiLCJhbGc...
token_type   : Bearer
```

### Error: "Status inesperado: 404"

**Causa**: Endpoint no existe o ruta incorrecta

**Solución**:
1. Verificar que blueprint `configuracion` está registrado
2. Verificar que rutas están bien escritas
3. Ver logs del servidor para más detalles

### Error: "La base de datos no está inicializada"

**Causa**: Archivo .db no existe

**Solución**:
```python
# Crear manualmente desde Python
from app import app, db
with app.app_context():
    db.create_all()
    print("Base de datos creada")
```

---

## 🔍 PRUEBAS MANUALES CON CURL

Si prefieres ejecutar pruebas manualmente, usa estos comandos:

### 1. Obtener Token
```bash
curl -X POST "http://127.0.0.1:5000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"password123"}'
```

**Respuesta esperada**:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "Bearer"
}
```

Guardar el token en variable:
```bash
TOKEN="eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### 2. Información del Sistema
```bash
curl -X GET "http://127.0.0.1:5000/api/configuracion/info-sistema" \
  -H "Authorization: Bearer $TOKEN"
```

**Respuesta esperada**:
```json
{
  "nombre_empresa": "PINFRA",
  "version": "2.0.0",
  "ambiente": "development",
  "base_datos": "SQLite"
}
```

### 3. Obtener Configuraciones
```bash
curl -X GET "http://127.0.0.1:5000/api/configuracion/configuraciones" \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Limpiar Caché
```bash
curl -X DELETE "http://127.0.0.1:5000/api/configuracion/cache" \
  -H "Authorization: Bearer $TOKEN"
```

**Respuesta esperada**:
```json
{
  "mensaje": "Caché limpiado correctamente",
  "timestamp": "2026-01-12T19:00:00.123456"
}
```

### 5. Optimizar Base de Datos
```bash
curl -X POST "http://127.0.0.1:5000/api/configuracion/optimizar" \
  -H "Authorization: Bearer $TOKEN"
```

### 6. Regenerar Índices
```bash
curl -X POST "http://127.0.0.1:5000/api/configuracion/indices" \
  -H "Authorization: Bearer $TOKEN"
```

### 7. Obtener Logs de Actividad
```bash
curl -X GET "http://127.0.0.1:5000/api/configuracion/logs?page=1&per_page=5" \
  -H "Authorization: Bearer $TOKEN"
```

### 8. Crear Respaldo
```bash
curl -X POST "http://127.0.0.1:5000/api/configuracion/respaldar" \
  -H "Authorization: Bearer $TOKEN"
```

### 9. Obtener Resumen de Auditoría
```bash
curl -X GET "http://127.0.0.1:5000/api/configuracion/auditoria/resumen" \
  -H "Authorization: Bearer $TOKEN"
```

### 10. Obtener Logs de Auditoría
```bash
curl -X GET "http://127.0.0.1:5000/api/configuracion/auditoria/logs?page=1&per_page=3" \
  -H "Authorization: Bearer $TOKEN"
```

---

## 📈 INTERPRETACIÓN DE RESULTADOS

### Respuestas Exitosas (200 OK)

**Información del Sistema**:
```json
{
  "nombre_empresa": "PINFRA",
  "version": "2.0.0",
  "ambiente": "development",
  "base_datos": "SQLite",
  "descripcion": "Sistema de Gestión de Almacén PINFRA v2.0"
}
```
→ ✅ Sistema operacional

**Logs de Actividad**:
```json
{
  "data": [
    {
      "id": 1,
      "tabla_afectada": "config",
      "tipo_accion": "READ",
      "fecha_accion": "2026-01-12T19:00:00",
      "usuario": "admin"
    }
  ],
  "total": 15,
  "pages": 3
}
```
→ ✅ Logs generándose correctamente

**Resumen de Auditoría**:
```json
{
  "total_logs": 15,
  "errores": 0
}
```
→ ✅ Sin errores registrados

### Respuestas de Error (4xx, 5xx)

**401 Unauthorized**: 
```json
{"msg": "Missing Authorization Header"}
```
→ ❌ Token faltante o inválido

**403 Forbidden**:
```json
{"mensaje": "No tienes permisos para esta acción"}
```
→ ❌ Usuario no tiene rol Administrador

**404 Not Found**:
```json
{"mensaje": "Recurso no encontrado"}
```
→ ❌ Endpoint no existe

**500 Internal Server Error**:
```json
{"error": "Error interno del servidor"}
```
→ ❌ Error en el servidor (ver logs)

---

## ✅ CHECKLIST FINAL

Cuando ejecutes las pruebas, verifica que obtengas:

### Módulo 1: Gestión de Respaldos
- [ ] Información del sistema obtenida (200 OK)
- [ ] Respaldo creado en servidor (200 OK)
- [ ] Archivo guardado en `./instance/backups/` ✅

### Módulo 2: Mantenimiento
- [ ] Caché limpiado (200 OK) ✅
- [ ] BD optimizada (200 OK) ✅
- [ ] Índices regenerados (200 OK) ✅

### Módulo 3: Información del Sistema
- [ ] Versión = "2.0.0" ✅
- [ ] Base de datos = "SQLite" ✅
- [ ] Empresa = "PINFRA" ✅

### Módulo 4: Auditoría
- [ ] Logs paginados obtenidos ✅
- [ ] Total de logs > 0 ✅
- [ ] Errores = 0 ✅
- [ ] Resumen de auditoría disponible ✅

---

## 🎯 CONCLUSIÓN ESPERADA

Si todas las pruebas pasan (✅):

```
╔══════════════════════════════════════════════════════════════════╗
║              ✅ MÓDULO 100% OPERACIONAL                         ║
╚══════════════════════════════════════════════════════════════════╝

✅ Gestión de Respaldos - FUNCIONAL
   → Crear, restaurar y descargar respaldos

✅ Mantenimiento del Sistema - FUNCIONAL
   → Limpiar caché, optimizar BD, regenerar índices

✅ Información del Sistema - FUNCIONAL
   → Mostrar versión, ambiente, estado

✅ Registro de Actividades - FUNCIONAL
   → Auditoría completa, logs con filtros

RECOMENDACIÓN: Pasar a producción ✨
```

---

## 📚 ARCHIVOS RELACIONADOS

1. **REPORTE_AUDITORIA_CONFIGURACION_COMPLETA.md**
   → Análisis completo del código fuente

2. **test_configuracion_manual.py**
   → Script de pruebas automatizadas (ejecutar)

3. **Rutas configuración**:
   - `src/routes/configuracion.py` (1,165 líneas)
   - `src/models/auditoria.py` (219 líneas)
   - `templates/modules/configuracion.html` (431 líneas)
   - `static/js/configuracion.js` (713 líneas)

---

## 🆘 SOPORTE

Si encuentras problemas:

1. **Ver logs del servidor**: Mira la consola donde corre `python app.py`
2. **Habilitar debugging**: Añade `app.config['DEBUG'] = True` en app.py
3. **Verificar BD**: Usa DB Browser para SQLite
4. **Ejecutar schema**: `python -c "from app import app, db; app.app_context().push(); db.create_all()"`

---

**Última actualización**: 12 de Enero de 2026  
**Versión**: 2.0.0  
**Estado**: Listo para validación ✅
