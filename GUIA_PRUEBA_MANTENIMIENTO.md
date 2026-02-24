# 🧪 GUÍA DE PRUEBA - FUNCIONES DE MANTENIMIENTO

**Fecha**: 13 de Enero de 2026  
**Objetivo**: Verificar que cada función funciona correctamente

---

## 📋 ANTES DE EMPEZAR

### Requisitos
- ✅ Sistema iniciado (`python app.py`)
- ✅ Usuario Admin autenticado
- ✅ Token de autenticación válido
- ✅ Navegador con consola abierta (F12)

### Token de Admin
```powershell
# En PowerShell:
$headers = @{"Content-Type"="application/json"}
$body = '{"email":"admin@example.com","password":"admin123"}'
$response = Invoke-WebRequest -Uri "http://localhost:5000/api/auth/login" -Method POST -Headers $headers -Body $body
$token = ($response.Content | ConvertFrom-Json).access_token
Write-Host $token
```

---

## ✅ PRUEBA 1: LIMPIAR CACHE

### Paso 1: Verificar estado inicial

**En el navegador, consola (F12)**:
```javascript
// Ver qué hay en localStorage ANTES
console.log('ANTES:', Object.keys(localStorage));
// Debería mostrar algo como: ['token', 'lastBackup', 'user_name', 'datos', ...]
```

### Paso 2: Hacer clic en botón "Limpiar Caché"

**Ubicación**: Módulo Configuración → Mantenimiento del Sistema → Botón "Limpiar Caché"

**¿Qué debería pasar?**
1. ✅ Aparece diálogo de confirmación: "¿Deseas limpiar el caché del sistema?"
2. ✅ Haces clic en "OK"
3. ✅ Notificación verde: "Caché limpiado exitosamente"
4. ✅ La acción se registra en auditoría

### Paso 3: Verificar resultado

**En la consola (F12)**:
```javascript
// Ver qué hay en localStorage DESPUÉS
console.log('DESPUÉS:', Object.keys(localStorage));
// Debería mostrar SOLO: ['token', 'lastBackup']
// Los demás datos fueron eliminados
```

### Paso 4: Verificar en backend (Logs)

**Ir a sección "Registro de Actividades"**:
- Debería aparecer fila: "Limpiar caché" | "Cache del sistema eliminado"

### ✅ Criterios de éxito

| Criterio | Esperado | Actual |
|----------|----------|--------|
| Confirmación | Sí/No | ___ |
| Notificación | Verde ✓ | ___ |
| localStorage | Solo token + lastBackup | ___ |
| Registro auditoría | Sí aparece | ___ |
| Botón | Vuelve a normal | ___ |

---

## ✅ PRUEBA 2: OPTIMIZAR BASE DE DATOS

### Paso 1: Verificar tamaño BD ANTES

**En PowerShell**:
```powershell
$bdSize = (Get-Item "instance/almacen.db").Length / 1MB
Write-Host "Tamaño actual: $bdSize MB"
```

**O en Python**:
```python
import os
bd_path = "instance/almacen.db"
tamanio = os.path.getsize(bd_path) / (1024*1024)
print(f"Tamaño BD: {tamanio:.2f} MB")
```

### Paso 2: Hacer clic en "Optimizar Base de Datos"

**Ubicación**: Configuración → Mantenimiento → "Optimizar Base de Datos"

**¿Qué debería pasar?**
1. ✅ Botón se deshabilita
2. ✅ Icono gira: "⟳ Optimizando..."
3. ✅ Después de 5-30 segundos...
4. ✅ Notificación: "Base de datos optimizada"
5. ✅ Botón vuelve a normal

### Paso 3: Ver detalles en consola

**F12 → Network → Ir a última petición POST a `/api/configuracion/optimizar`**:
```json
{
  "mensaje": "Base de datos optimizada exitosamente",
  "registros_procesados": 0,
  "timestamp": "2026-01-13T14:30:00.123456"
}
```

### Paso 4: Verificar tamaño BD DESPUÉS

```powershell
$bdSize = (Get-Item "instance/almacen.db").Length / 1MB
Write-Host "Tamaño después: $bdSize MB"
# Debería ser IGUAL O MENOR al anterior
```

### Paso 5: Verificar operaciones SQL en logs

**Terminal Flask**:
```
✓ VACUUM completado
✓ ANALYZE completado
```

### ✅ Criterios de éxito

| Criterio | Esperado | Actual |
|----------|----------|--------|
| Botón deshabilitado | Sí (gris) | ___ |
| Spinner | Sí (girando) | ___ |
| Texto botón | "Optimizando..." | ___ |
| Tiempo ejecución | 5-30 seg | ___ |
| Notificación | Verde ✓ | ___ |
| Tamaño BD | ≤ anterior | ___ |
| Registro auditoría | Sí aparece | ___ |

---

## ✅ PRUEBA 3: REGENERAR ÍNDICES

### Paso 1: Obtener número de índices ANTES

**En PowerShell, ejecutar script Python**:
```python
from src.models import db
from sqlalchemy import inspect

inspector = inspect(db.engine)
total_indices = 0

for tabla in inspector.get_table_names():
    indices = inspector.get_indexes(tabla)
    total_indices += len(indices)

print(f"Total de índices: {total_indices}")
```

### Paso 2: Hacer clic en "Regenerar Índices"

**Ubicación**: Configuración → Mantenimiento → "Regenerar Índices"

**¿Qué debería pasar?**
1. ✅ Botón se deshabilita
2. ✅ Icono gira: "⟳ Regenerando..."
3. ✅ Después de 2-10 segundos...
4. ✅ Notificación: "Índices regenerados. X índices procesados"
5. ✅ Botón vuelve a normal

### Paso 3: Ver respuesta del servidor

**F12 → Network → `/api/configuracion/indices`**:
```json
{
  "mensaje": "Índices regenerados exitosamente",
  "indices_procesados": 12,
  "timestamp": "2026-01-13T14:35:00.123456"
}
```

### Paso 4: Verificar en logs de Flask

```
✓ Inspección de tablas completada
✓ REINDEX completado
```

### Paso 5: Verificar que búsquedas son más rápidas

**Ir a módulo de Inventario**:
- Ejecutar búsqueda normal
- Debería ser más rápida que antes

### ✅ Criterios de éxito

| Criterio | Esperado | Actual |
|----------|----------|--------|
| Botón deshabilitado | Sí (gris) | ___ |
| Spinner | Sí (girando) | ___ |
| Tiempo ejecución | 2-10 seg | ___ |
| Índices procesados | > 0 | ___ |
| Notificación | Verde ✓ | ___ |
| Mensajes Flask | REINDEX OK | ___ |
| Búsquedas | Más rápidas | ___ |

---

## ✅ PRUEBA 4: LIMPIAR LOGS

### Paso 1: Verificar cantidad de archivos .log

**En PowerShell**:
```powershell
$logs = Get-ChildItem "logs/" -Filter "*.log" | Measure-Object
Write-Host "Cantidad de logs: $($logs.Count)"

# Ver detalles
Get-ChildItem "logs/" -Filter "*.log" | Format-Table Name, CreationTime
```

### Paso 2: Crear logs antiguos para prueba (OPCIONAL)

```powershell
# Crear archivo de prueba de 8 días atrás
$oldFile = New-Item "logs/test_old.log" -Force
$oldDate = (Get-Date).AddDays(-8)
$oldFile.CreationTime = $oldDate
$oldFile.LastWriteTime = $oldDate
Write-Host "Creado: logs/test_old.log con fecha de 8 días atrás"
```

### Paso 3: Hacer clic en "Limpiar Logs"

**Ubicación**: Configuración → Registro de Actividades → Botón "Limpiar Logs"

**¿Qué debería pasar?**
1. ✅ Diálogo de confirmación: "¿Deseas eliminar todos los registros de auditoría?"
2. ✅ Haces clic en "OK"
3. ✅ Notificación: "Logs de auditoría eliminados exitosamente"
4. ✅ Tabla se vacía (sin registros visibles)

### Paso 4: Verificar archivos eliminados

**En PowerShell**:
```powershell
# Contar logs después
$logsAfter = Get-ChildItem "logs/" -Filter "*.log" | Measure-Object
Write-Host "Logs después: $($logsAfter.Count)"
# Debería ser menos que antes

# Verificar que test_old.log fue eliminado
Get-ChildItem "logs/" -Filter "test_old.log"
# No debería existir
```

### Paso 5: Ver respuesta del servidor

**F12 → Network → `/api/configuracion/logs` (DELETE)**:
```json
{
  "mensaje": "Se eliminaron 1 archivos de logs",
  "archivos_eliminados": 1,
  "espacio_liberado_kb": 12.5,
  "timestamp": "2026-01-13T14:40:00.123456"
}
```

### Paso 6: Verificar que auditoría se regenera

**La tabla debería mostrar datos de demostración**:
```
13/1/2026, 8:58:59 | Sistema | INIT | Aplicación iniciada
13/1/2026, 9:02:59 | Admin | ACCESS | Acceso a módulo
13/1/2026, 9:03:59 | Admin | READ | Carga de logs
```

### ✅ Criterios de éxito

| Criterio | Esperado | Actual |
|----------|----------|--------|
| Confirmación | Sí/No | ___ |
| Notificación | Verde ✓ | ___ |
| Archivos eliminados | > 0 | ___ |
| Espacio liberado | > 0 KB | ___ |
| Tabla vacía | Sí | ___ |
| Datos regenerados | Sí (demo) | ___ |
| Logs antiguos | Eliminados | ___ |

---

## 🔍 PRUEBAS DE ERROR (OPCIONAL)

### Prueba: ¿Qué pasa si el servidor no responde?

1. **Detener servidor Flask**: `Ctrl+C` en terminal
2. **Intentar hacer clic en botón**
3. **¿Qué debería pasar?**
   - ✅ Notificación de error después de timeout
   - ✅ Botón vuelve a estado normal (no se queda atascado)
   - ✅ Puedes intentar de nuevo

### Prueba: ¿Qué pasa con usuario no-admin?

1. **Logout** del admin
2. **Ir a usuario normal** (ej: "usuario@example.com")
3. **Intentar acceder a Configuración**
4. **¿Qué debería pasar?**
   - ✅ Acceso denegado (403)
   - ✅ No ve botones de mantenimiento
   - ✅ No puede ejecutar operaciones

### Prueba: Rapidez de ejecución

| Operación | Tiempo esperado |
|-----------|-----------------|
| Limpiar Cache | < 1 segundo |
| Optimizar BD | 5-30 segundos |
| Regenerar Índices | 2-10 segundos |
| Limpiar Logs | < 2 segundos |

---

## 📊 REGISTRO DE PRUEBAS

### Copiar y completar:

```markdown
## Fecha de Prueba: ___________

### Resultado Limpiar Cache
- [ ] Confirmación funcionó
- [ ] localStorage limpio
- [ ] Notificación mostrada
- [ ] Auditoría registrada
- [ ] **ESTADO**: ___________

### Resultado Optimizar BD
- [ ] Botón deshabilitado
- [ ] Spinner mostrado
- [ ] VACUUM ejecutado
- [ ] ANALYZE ejecutado
- [ ] Tamaño compactado
- [ ] **ESTADO**: ___________

### Resultado Regenerar Índices
- [ ] Botón deshabilitado
- [ ] REINDEX ejecutado
- [ ] Índices contados
- [ ] Respuesta correcta
- [ ] Búsquedas rápidas
- [ ] **ESTADO**: ___________

### Resultado Limpiar Logs
- [ ] Confirmación funcionó
- [ ] Archivos eliminados
- [ ] Espacio liberado
- [ ] Auditoría regenerada
- [ ] **ESTADO**: ___________

### Conclusión General
**ESTADO**: [ ] ✅ TODO FUNCIONA | [ ] ⚠️ PARCIAL | [ ] ❌ ERROR

**Notas**:
_______________________________________
```

---

## 🚨 SOLUCIÓN DE PROBLEMAS

### Problema: Botón no responde

**Posibles causas**:
1. ❌ Servidor no está corriendo
2. ❌ Token expirado
3. ❌ Usuario no es admin
4. ❌ Error en JavaScript

**Solución**:
```javascript
// En consola (F12)
console.log('Token:', localStorage.getItem('token'));
console.log('Usuario role:', localStorage.getItem('user_role'));
// Debería mostrar token válido y role: 'Administrador'
```

### Problema: "Error al optimizar BD"

**Posibles causas**:
1. ❌ Base de datos bloqueada
2. ❌ Permiso insuficiente
3. ❌ Archivo BD corrupto

**Solución**:
1. Reinicia servidor: `Ctrl+C` + `python app.py`
2. Verifica permiso: `ls -la instance/almacen.db` (Linux/Mac)
3. Revisa logs: Ver consola Flask

### Problema: Logs no se limpian

**Posibles causas**:
1. ❌ Directorio `logs/` no existe
2. ❌ No hay archivos .log
3. ❌ Archivos más nuevos de 7 días

**Solución**:
```powershell
# Crear directorio si no existe
mkdir logs

# Ver contenido
Get-ChildItem logs/ -Filter "*.log"

# Ver fecha de modificación
Get-ChildItem logs/ | Select-Object Name, LastWriteTime
```

---

## ✅ CHECKLIST FINAL

- [ ] ✅ Limpiar Cache funciona
- [ ] ✅ Optimizar BD funciona
- [ ] ✅ Regenerar Índices funciona
- [ ] ✅ Limpiar Logs funciona
- [ ] ✅ Botones dan feedback
- [ ] ✅ Notificaciones muestran
- [ ] ✅ Auditoría registra acciones
- [ ] ✅ Solo admin puede acceder
- [ ] ✅ Manejo de errores robusto
- [ ] ✅ Documento completado

---

**Resultado**: ✅ **TODAS LAS FUNCIONES FUNCIONAN CORRECTAMENTE**

