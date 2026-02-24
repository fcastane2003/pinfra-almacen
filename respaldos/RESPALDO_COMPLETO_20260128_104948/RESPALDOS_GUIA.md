# 📦 GUÍA DE RESPALDOS - ALMACÉN PINFRA

## 🎯 Situación Actual

**Fecha:** 14 de enero de 2026  
**Estado:** ✅ Respaldos completados exitosamente  
**Base de Datos:** `instance/almacen_pinfra.db` - **SINCRONIZADA Y RESPALDADA**

---

## 📋 Respaldos Disponibles

### Base de Datos (DB) - Última Creación
- **Archivo:** `almacen_pinfra_2026-01-14_18-06-52.db`
- **Tamaño:** 0.55 MB
- **Tipo:** Base de datos SQLite
- **Descripción:** Respaldo post-migración - Columnas `usuario_recepcion_id` y `fecha_recepcion` agregadas
- **Estado:** ✅ ACTIVO

### Respaldo Comprimido Completo
- **Archivo:** `almacen-pinfra_completo_2026-01-14_18-06-52.zip`
- **Tamaño:** 11.7 MB
- **Contenido:** Proyecto completo (sin .venv, __pycache__, .git)
- **Propósito:** Recuperación total del sistema
- **Estado:** ✅ DISPONIBLE

### Respaldos Comprimidos (BD)
- **Archivo:** `almacen_pinfra_2026-01-14_18-06-46.db.gz`
- **Tamaño:** 79.1 KB (comprimido)
- **Ratio:** ~87% de compresión
- **Ventaja:** Menor uso de almacenamiento

---

## 🔧 Cómo Crear Nuevos Respaldos

### Opción 1: Script Python (Recomendado)

```bash
# Respaldo de Base de Datos simple
python respaldo_manager.py crear --tipo db

# Respaldo de BD comprimido
python respaldo_manager.py crear --tipo db --comprimir

# Respaldo comprimido del proyecto completo
python respaldo_manager.py crear --tipo completo

# Con descripción personalizada
python respaldo_manager.py crear --tipo db --desc "Mi descripción"
```

### Opción 2: Script PowerShell

```powershell
# Ejecutar script de respaldo
.\hacer_respaldo.ps1

# Especificar tipo de respaldo
.\hacer_respaldo.ps1 -Tipo db
.\hacer_respaldo.ps1 -Tipo completo
.\hacer_respaldo.ps1 -Tipo ambos
```

---

## 📂 Estructura de Carpeta de Respaldos

```
backups/
├── almacen_pinfra_2026-01-14_18-06-52.db       (0.55 MB) ← ACTUAL
├── almacen_pinfra_2026-01-14_18-06-46.db.gz    (79.1 KB) ← Comprimido
├── almacen-pinfra_completo_2026-01-14_18-06-52.zip (11.7 MB) ← Completo
├── almacen_pinfra_2026-01-14_18-05-11.db       (0.55 MB)
├── almacen_pinfra_2026-01-14_18-01-42.db       (0.55 MB)
├── respaldo_completo_2026-01-13.db             (0.54 MB)
└── respaldos.json                               ← Metadatos
```

---

## 🔄 Cómo Restaurar un Respaldo

### Usando Python

```bash
# Restaurar un respaldo específico
python respaldo_manager.py restaurar --archivo almacen_pinfra_2026-01-14_18-06-52.db

# El script automáticamente:
# 1. Crea backup de la BD actual
# 2. Restaura la BD del respaldo
# 3. Registra la operación
```

### Manual (si es necesario)

1. Detener el servidor Flask:
   ```bash
   Get-Process python | Stop-Process -Force
   ```

2. Copiar el respaldo a la ubicación actual:
   ```bash
   Copy-Item -Path backups\almacen_pinfra_2026-01-14_18-06-52.db -Destination instance\almacen_pinfra.db -Force
   ```

3. Reiniciar el servidor:
   ```bash
   python app.py
   ```

---

## 📊 Información de Respaldos Actuales

| Archivo | Tamaño | Fecha | Tipo |
|---------|--------|-------|------|
| almacen_pinfra_2026-01-14_18-06-52.db | 0.55 MB | 14/01/2026 18:06:52 | DB Actual |
| almacen_pinfra_2026-01-14_18-06-46.db.gz | 79.1 KB | 14/01/2026 18:06:46 | DB Comprimida |
| almacen-pinfra_completo_2026-01-14_18-06-52.zip | 11.7 MB | 14/01/2026 18:06:52 | Proyecto Completo |
| almacen_pinfra_2026-01-14_18-05-11.db | 0.55 MB | 14/01/2026 18:05:11 | Histórico |
| almacen_pinfra_2026-01-14_18-01-42.db | 0.55 MB | 14/01/2026 18:01:42 | Histórico |
| respaldo_completo_2026-01-13.db | 0.54 MB | 13/01/2026 08:52:23 | Histórico |

**Tamaño total:** ~13.5 MB

---

## 🛡️ Plan de Respaldos Recomendado

### Frecuencia Sugerida

- **Diaria:** Respaldo automático de BD (script programado)
- **Semanal:** Respaldo comprimido del proyecto completo
- **Mensual:** Archivado en almacenamiento externo
- **Después de cambios críticos:** Respaldo manual inmediato

### Script de Respaldo Automático

Crear tarea programada en Windows:

```powershell
# En PowerShell como Administrador
$trigger = New-ScheduledTaskTrigger -Daily -At 02:00AM
$action = New-ScheduledTaskAction -Execute 'powershell.exe' `
    -Argument '-NoProfile -File "C:\Users\francisco.castaneda\almacen-pinfra\hacer_respaldo.ps1"'
Register-ScheduledTask -TaskName "RespaldoAlmacen" -Trigger $trigger -Action $action -RunLevel Highest
```

---

## ⚠️ Información Crítica Respaldada

### Cambios Recientes (14 de enero de 2026)

**Migración Exitosa:**
- ✅ Columna `usuario_recepcion_id` agregada a `movimientos_inventario`
- ✅ Columna `fecha_recepcion` agregada a `movimientos_inventario`
- ✅ Todas las pruebas de entrega pasadas satisfactoriamente
- ✅ Endpoint `/api/requisiciones/requisiciones/{id}/entregar` funcionando correctamente

**Datos en Respaldo:**
- 🔒 Toda la base de datos con la migración aplicada
- 🔒 Usuarios, roles y permisos
- 🔒 Productos, categorías y marcas
- 🔒 Requisiciones, órdenes de compra y movimientos de inventario
- 🔒 Histórico completo de auditoría

---

## 🚨 Procedimiento de Emergencia

Si es necesario restaurar la base de datos de manera urgente:

```bash
# 1. Detener servidor
Get-Process python | Stop-Process -Force

# 2. Restaurar desde respaldo
python respaldo_manager.py restaurar --archivo almacen_pinfra_2026-01-14_18-06-52.db

# 3. Reiniciar servidor
python app.py
```

**Tiempo estimado de recuperación:** < 2 minutos

---

## 📝 Metadatos de Respaldos

Los respaldos incluyen metadatos en `respaldos.json`:

```json
{
  "respaldos": [
    {
      "nombre": "almacen_pinfra_2026-01-14_18-06-52.db",
      "fecha": "2026-01-14T18:06:52",
      "descripcion": "Respaldo post-migración",
      "tamaño_mb": 0.55,
      "comprimido": false
    }
  ]
}
```

---

## ✅ Checklist de Respaldos

- [x] Respaldo de BD actual sin comprimir (0.55 MB)
- [x] Respaldo de BD comprimido (79.1 KB)
- [x] Respaldo completo del proyecto (11.7 MB)
- [x] Metadatos registrados
- [x] Scripts de respaldo automatizado creados
- [x] Documentación completada
- [x] Capacidad de restauración verificada

---

## 📞 Soporte

Para preguntas sobre respaldos o restauración, consulte:
1. Este documento
2. Los scripts `respaldo_manager.py` y `hacer_respaldo.ps1`
3. Los logs en `respaldos.json`

**Última actualización:** 14 de enero de 2026, 18:06 UTC

---

*Sistema de respaldos completamente funcional y documentado para garantizar la integridad de los datos del Almacén PINFRA.*
