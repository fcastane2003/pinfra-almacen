# 🎯 CASOS DE USO PRÁCTICOS - MANTENIMIENTO

---

## 📖 ESCENARIOS REALES Y CÓMO RESOLVERLOS

---

## 📱 CASO 1: El sistema se siente lento por las mañanas

### Síntoma
> "Al iniciar el día, el sistema está lentísimo. Las búsquedas tardan 10 segundos. Pero después de 1 hora mejora."

### Causa probable
```
PROBLEMA
  ├─ Cache del navegador lleno de datos de ayer
  ├─ Sesiones viejas en BD
  └─ Índices fragmentados
```

### Solución

**PASO 1: Limpiar Cache**
```
Hora: 08:55 (antes de que lleguen usuarios)

Acción: Click en "Limpiar Caché"
├─ Limpia localStorage
├─ Limpia sesiones Flask
└─ Resultado: ✅ Navegador limpio

Tiempo: < 1 segundo
```

**PASO 2: Optimizar BD**
```
Hora: 09:00 (si es posible en horario sin usuarios)

Acción: Click en "Optimizar Base de Datos"
├─ Ejecuta VACUUM
├─ Ejecuta ANALYZE
└─ Resultado: ✅ BD compacta

Tiempo: 5-30 segundos
```

**PASO 3: Regenerar Índices** (opcional si es muy lento)
```
Hora: Una vez por semana (no diaria)

Acción: Click en "Regenerar Índices"
├─ Reconstruye índices
└─ Resultado: ✅ Búsquedas ultrarápidas

Tiempo: 2-10 segundos
```

### Resultado esperado
```
ANTES:  Búsquedas = 10 segundos 😴
DESPUÉS: Búsquedas = 1 segundo ⚡
Mejora: 90% más rápido 🎉
```

---

## 💾 CASO 2: Espacio en disco se está agotando

### Síntoma
> "El servidor tiene poco espacio libre. La BD crece cada día aunque no agregamos datos."

### Causa probable
```
PROBLEMA
  ├─ BD fragmentada (hay agujeros en el archivo)
  ├─ Logs acumulados de meses
  └─ Cache temporal no limpiado
```

### Solución

**Diagnóstico:**
```powershell
# Ver tamaño actual
$bd = (Get-Item "instance/almacen.db").Length / 1MB
$logs = (Get-ChildItem "logs/" | Measure-Object -Sum Length).Sum / 1MB
Write-Host "BD: $bd MB"
Write-Host "Logs: $logs MB"
```

**PASO 1: Limpiar Logs URGENTE**
```
Acción: Click en "Limpiar Logs"
├─ Elimina logs > 7 días
├─ Ejemplo: 3 meses de logs = 200 MB liberados
└─ Resultado: ✅ Espacio liberado

Espacio liberado: 50-200 MB típicamente
```

**PASO 2: Optimizar BD**
```
Acción: Click en "Optimizar Base de Datos"
├─ VACUUM compacta BD
├─ Elimina fragmentación
└─ Resultado: ✅ Archivo más pequeño

Ejemplo:
  ANTES: 500 MB
  DESPUÉS: 300 MB
  Ahorrada: 200 MB 🎉
```

### Resultado esperado
```
Espacio liberado total: 250-400 MB
Problema resuelto: ✅ Hay espacio nuevamente
```

---

## 🔍 CASO 3: Las búsquedas de productos son lentas

### Síntoma
> "Cuando busco un producto en inventario, tarda 15 segundos en mostrar resultados."

### Causa probable
```
PROBLEMA
  ├─ Índices fragmentados
  ├─ BD no optimizada
  └─ Cache lleno
```

### Solución

**PASO 1: Limpiar Cache**
```
Acción: Click en "Limpiar Caché"
Resultado: Cache limpio
Tiempo: < 1 segundo
```

**PASO 2: Optimizar BD**
```
Acción: Click en "Optimizar Base de Datos"
├─ ANALYZE actualiza estadísticas de búsqueda
└─ Resultado: SQL más eficiente

Tiempo: 5-30 segundos
```

**PASO 3: Regenerar Índices (IMPORTANTE)**
```
Acción: Click en "Regenerar Índices"
├─ Reconstruye idx_producto_codigo
├─ Reconstruye idx_producto_nombre
└─ Resultado: ✅ Búsquedas ultrarápidas

Tiempo: 2-10 segundos
```

### Resultado esperado
```
ANTES:  Búsqueda tarda = 15 segundos
DESPUÉS: Búsqueda tarda = 0.5 segundos
Mejora: 30x más rápido 🚀
```

---

## 📊 CASO 4: Auditoría muestra datos incorrectos o repetidos

### Síntoma
> "Los logs de auditoría muestran datos duplicados o inconsistentes. La tabla está confusa."

### Causa probable
```
PROBLEMA
  ├─ Caché del navegador desincronizado
  ├─ localStorage corrupto
  └─ Sesión estancada
```

### Solución

**PASO 1: Limpiar Cache (RECOMENDADO)**
```
Acción: Click en "Limpiar Caché"
├─ Limpia localStorage
├─ Limpia sesiones
└─ Resultado: ✅ Todo sincronizado

Nota: Es como "reiniciar" el navegador
```

**PASO 2: Recargar página**
```
Acción: F5 (recargar navegador)
Resultado: Nueva conexión fresca a BD
```

**PASO 3: Ver auditoría actualizada**
```
Resultado esperado:
  ✅ Datos consistentes
  ✅ Sin duplicados
  ✅ Sincronizado con BD
```

---

## 🛡️ CASO 5: El sistema se vuelve inestable después de cambios grandes

### Síntoma
> "Después de agregar muchos productos y luego eliminar algunos, el sistema funciona irregular."

### Causa probable
```
PROBLEMA
  ├─ BD fragmentada por muchas inserciones/eliminaciones
  ├─ Índices desactualizados
  └─ Estadísticas obsoletas
```

### Solución (MANTENIMIENTO COMPLETO)

**PASO 1: Respaldo (SEGURIDAD)**
```
Acción: Click en "Respaldar Base de Datos"
Resultado: Copia de seguridad creada

⚠️ IMPORTANTE: Siempre respaldo ANTES de mantenimiento
```

**PASO 2: Limpiar Cache**
```
Acción: Click en "Limpiar Caché"
Resultado: RAM limpia
```

**PASO 3: Optimizar BD**
```
Acción: Click en "Optimizar Base de Datos"
├─ VACUUM reorganiza datos
├─ ANALYZE recalcula estadísticas
└─ Resultado: ✅ BD renovada
```

**PASO 4: Regenerar Índices**
```
Acción: Click en "Regenerar Índices"
Resultado: Índices reconstruidos
```

**PASO 5: Limpiar Logs**
```
Acción: Click en "Limpiar Logs"
Resultado: Espacio liberado
```

### Resultado esperado
```
ANTES:  Sistema inestable, lento, irregular
DESPUÉS: Sistema estable, rápido, consistente ✅

Duración total: 1-3 minutos
Impacto usuarios: Mínimo si es fuera de horario
```

---

## ⏰ CASO 6: Plan de mantenimiento semanal

### Situación ideal
```
Quiero implementar un plan de mantenimiento
para que el sistema nunca se degrade
```

### Solución: CRONOGRAMA

**Lunes a Viernes:**
```
08:55 - 09:00
├─ Limpiar Cache (< 1 seg)
└─ Actividad: No hay usuarios todavía ✅

18:05 - 18:35
├─ Optimizar Base de Datos (30 seg)
├─ Actividad: Usuarios en camino a casa
└─ Impacto: Bajo ✅
```

**Viernes al cierre:**
```
17:55 - 18:10
├─ Limpiar Logs (2 seg)
├─ Regenerar Índices (10 seg)
├─ Respaldar BD (5 seg)
└─ Actividad: Baja, cierre del día ✅

Duración: 20 minutos
Beneficio: Fin de semana sin problemas
```

**Domingo por la noche:**
```
20:00 - 20:15
├─ Limpiar Cache
├─ Optimizar BD
├─ Regenerar Índices
├─ Limpiar Logs (>7 días)
├─ Respaldar BD
└─ Resultado: Sistema perfecto para lunes ✅

Duración: 15 minutos
Beneficio: Lunes sin problemas de rendimiento
```

---

## 🚨 CASO 7: Problema de urgencia - Sistema se congela

### Situación crítica
```
El sistema se congeló. Está lentísimo.
¿Qué hago ahora?
```

### Solución de emergencia (3 PASOS)

**PASO 1: LIMPIAR CACHE (INMEDIATO)**
```
⏰ Tiempo: < 1 segundo
Acción: Click en "Limpiar Caché"
Resultado: Generalmente resuelve el problema 80% de las veces
```

**PASO 2: RESTART DEL NAVEGADOR (Si no resuelve)**
```
⏰ Tiempo: 10 segundos
Acción: 
  1. Cierra todas las pestañas
  2. Cierra navegador completamente
  3. Abre de nuevo
Resultado: Limpia todo el caché del sistema operativo
```

**PASO 3: REINICIAR SERVIDOR FLASK (Último recurso)**
```
⏰ Tiempo: 30 segundos
Acción:
  1. Terminal: Ctrl+C
  2. Espera 5 segundos
  3. python app.py
Resultado: Sistema como nuevo
```

---

## 💡 CASO 8: Mejora preventiva vs Correctiva

### Estrategia PREVENTIVA (Recomendada)
```
Hacer mantenimiento regularmente:

├─ Limpiar Cache    → Diaria
├─ Optimizar BD     → Semanal
├─ Regenerar Índices → Mensual
└─ Limpiar Logs     → Semanal

VENTAJAS:
  ✅ Nunca hay problemas
  ✅ Sistema siempre rápido
  ✅ No hay urgencias
  ✅ Tranquilidad
```

### Estrategia CORRECTIVA (No recomendada)
```
Esperar a que falle, luego reparar:

├─ Sistema se ralentiza
├─ Usuarios se quejan
├─ Hacer mantenimiento urgente
└─ Estresa a todos

DESVENTAJAS:
  ❌ Impacto en usuarios
  ❌ Pérdida de productividad
  ❌ Estrés
  ❌ Puede ser más complejo
```

### Recomendación
```
🎯 USAR ESTRATEGIA PREVENTIVA

Tiempo invertido: 20 minutos/semana
Problema evitados: Infinitos
Tranquilidad: 💯
```

---

## 🎓 MATRIZ DE DECISIÓN

### "¿Cuándo ejecutar qué operación?"

```
┌──────────────────────────────────────────────────────┐
│ PROBLEMA              │ SOLUCIÓN                     │
├──────────────────────────────────────────────────────┤
│ Sistema lento         │ 1. Cache 2. Optimizar BD    │
│ BD muy grande         │ 1. Optimizar BD 2. Logs     │
│ Búsquedas lentas      │ Regenerar Índices           │
│ Espacio bajo          │ 1. Logs 2. Optimizar BD     │
│ Auditoría confusa     │ Cache                       │
│ Inestabilidad gen.    │ Todo (Cache→Opt→Índices)   │
│ Después de cambios    │ Respaldo → Mantenimiento    │
│ Mantenimiento rutina  │ Cache(d)→Opt(s)→Índices(m) │
│                                                      │
│ 📌 Ejecutar en:       │ 🕐 Horario bajo actividad  │
│ 📌 Nunca sin:         │ ⚠️ Respaldo previo         │
│ 📌 Frecuencia:        │ 📅 Ver casos de uso        │
└──────────────────────────────────────────────────────┘
```

---

## 📋 CHECKLIST DE IMPLEMENTACIÓN

```
IMPLEMENTAR MANTENIMIENTO PREVENTIVO

Day 1 (Hoy):
  ☑️ Ejecutar Limpiar Cache
  ☑️ Ejecutar Optimizar BD
  ☑️ Ejecutar Regenerar Índices
  ☑️ Ejecutar Limpiar Logs
  ☑️ Verificar que todo funciona

Semana 1:
  ☑️ Lunes 09:00 → Limpiar Cache
  ☑️ Viernes 18:00 → Optimizar BD
  ☑️ Viernes 18:10 → Limpiar Logs

Mes 1:
  ☑️ Primer lunes del mes → Regenerar Índices
  ☑️ Todos los viernes → Limpiar Cache (diaria)
  ☑️ Todos los viernes → Optimizar BD

Documentar:
  ☑️ Crear calendario de mantenimiento
  ☑️ Asignar responsable
  ☑️ Revisar resultados
```

---

## 📞 TABLA DE CONTACTO/RECURSOS

| Problema | Solución Rápida | Tiempo | Riesgo |
|----------|-----------------|--------|--------|
| 🐌 Lento | Cache + Opt BD | 1 min | ✅ Nulo |
| 💾 Espacio | Logs + Opt BD | 2 min | ✅ Bajo |
| 🔍 Búsqueda | Índices | 2 min | ✅ Nulo |
| 🔀 Datos confusos | Cache | 1 min | ✅ Nulo |
| 🆘 Emergencia | Restart | 5 min | ✅ Bajo |

---

**Conclusión**: Implementa un **plan de mantenimiento preventivo** para evitar problemas. ✅

