# GUÍA PASO A PASO - CÓMO RESOLVER LAS DISCREPANCIAS

## Visión General

Tienes un archivo Excel (`REPORTE_DISCREPANCIAS.xlsx`) con datos validados físicamente que no coinciden con lo que marca el sistema. Esto se va a resolver en 4 pasos simples.

---

## PASO 1: Entender el Problema (5 minutos)

### ¿Qué hay de mal?

**A. Requisiciones bloqueadas (3):**
```
El sistema NO deja entregar estos productos porque marca stock = 0:

1. Escoba plástico grande (PROD-027)
   - Belem Garibay quiere llevarse 1 unidad
   - Requisición: REQ-230126-025
   - Sistema: "No hay stock"
   - Real: Tampoco hay (stock = 0)
   → PROBLEMA: ¿Por qué ella pidió algo que no existe?

2. Pino del Bosque (PROD-068)
   - Armando Hernandez quiere llevarse X unidades
   - Requisición: REQ-230126-035
   - Sistema: Dice que hay 2 unidades
   - Real: No hay ninguna (stock = 0)
   → PROBLEMA: Sistema está equivocado en 2 unidades
   
   - Rosa Isela quiere llevarse X unidades
   - Requisición: REQ-230126-039
   - Sistema: Dice que hay 2 unidades
   - Real: No hay ninguna (stock = 0)
   → PROBLEMA: Sistema está equivocado en 2 unidades
```

**B. 4 productos esperando llegar:**
```
Son órdenes de compra que aún no han llegado físicamente:
- PROD-086, PROD-087, PROD-098, PROD-099
→ ACCIÓN: Marcarlos como "PENDIENTE"
```

**C. 58 productos con cifras diferentes:**
```
Ejemplos:
- PROD-008: Sistema dice 3,940, realidad es 2,430 (-1,510)
- PROD-074: Sistema dice 332, realidad es 142 (-190)
- PROD-009: Sistema dice 13,989, realidad es 13,800 (-189)

→ ACCIÓN: Actualizar sistema para que diga la realidad
```

---

## PASO 2: Ejecutar la Corrección Automática (3 minutos)

### Abre una terminal PowerShell

```powershell
cd c:\Users\francisco.castaneda\almacen-pinfra
python correccion_completa.py
```

### ¿Qué va a ver?

```
[1/4] Leyendo REPORTE_DISCREPANCIAS.xlsx...
✓ Archivo encontrado
✓ 104 productos leídos del Excel

[2/4] Validando productos en base de datos...
✓ Usuario admin encontrado

[3/4] Actualizando stocks...
(mostrará cambios de 58 productos)

[4/4] Guardando cambios en la base de datos...
✓ Cambios guardados exitosamente

RESUMEN DE CORRECCIÓN
✓ Productos actualizados: 58
⏳ Productos PENDIENTE (no actualizar): 4
📊 Principales cambios de stock:
   1. PROD-008: 3940.00 → 2430.00 (Δ -1510.00)
   2. PROD-074: 332.00 → 142.00 (Δ -190.00)
   ... y 56 más

[✓] CORRECCIÓN COMPLETADA EXITOSAMENTE
```

### ✅ Si ve eso = Todo fue bien

Si hay errores, anota el mensaje y contacte al soporte.

---

## PASO 3: Investigación Manual (15-30 minutos)

### Investigar PROD-027 (Escoba plástico grande)

**Preguntas:**
1. ¿Por qué Belem Garibay pidió un producto que no existe?
2. ¿Se entregó por error de otra fuente?
3. ¿Debería cancelarse la requisición?

**Acción sugerida:**
```
- Contactar a Belem Garibay
- Preguntar: "¿Recibiste la escoba plástico grande el 23/01?"
- Si sí → Requisición fue entregada, solo hay que actualizar en sistema
- Si no → Requisición está incorrecta, cancelarla
```

### Investigar PROD-068 (Pino del Bosque)

**Preguntas:**
1. ¿Sistema dice que hay 2 unidades, pero físico tiene 0?
2. ¿Se perdieron 2 unidades?
3. ¿Se entregaron sin registrar?

**Acción sugerida:**
```
- Revisar historial de PROD-068 en últimos días
- Contar físicamente las unidades
- Si hay 0 → El Excel tiene razón
- Si hay 2 → Hay una discrepancia sin explicar
```

**Contactar a:**
- Armando Hernandez (REQ-230126-035)
- Rosa Isela (REQ-230126-039)

Preguntar: "¿Recibieron Pino del Bosque?"

---

## PASO 4: Marcar Productos Pendiente (5 minutos)

### En el sistema, para cada uno de estos 4 productos:

```
1. PROD-086 (Disco Melamina 20)
2. PROD-087 (Disco Bonette 19)
3. PROD-098 (Cuñas de 3 Pulgadas)
4. PROD-099 (Espátula Flexible de 2 pulgadas)
```

### Hacer:

```
1. Ir a Inventario → Productos
2. Buscar PROD-086
3. Editar producto
4. En "Observaciones" o crear campo "estado_recepcion" escribir:
   "PENDIENTE DE RECEPCIÓN - No permitir requisiciones"
5. Guardar
6. Repetir para los otros 3
```

### Resultado:
El sistema sabrá que estos productos están esperando llegar y no los ofrecerá en requisiciones.

---

## PASO 5: Verificación Final (1 minuto)

```powershell
python verificar_correccion_completa.py
```

### ¿Qué debería ver?

```
VERIFICACIÓN DE CORRECCIÓN DE DISCREPANCIAS

[1/3] Validando stocks...
✓ Productos con stock correcto: 104
⚠️  Productos con discrepancias: 0
⏳ Productos PENDIENTE: 4

[2/3] Verificando requisiciones bloqueadas...
  REQ-230126-025: Pendiente (deberá estar pendiente)
  REQ-230126-035: Pendiente (deberá estar pendiente)
  REQ-230126-039: Pendiente (deberá estar pendiente)

  Requisiciones bloqueadas: 3
  Requisiciones desbloqueadas: 0

[3/3] Estadísticas generales...
  Total de productos: 104
  Productos sin stock: X
  Productos con stock: Y
  Stock total en sistema: Z unidades

✓ VERIFICACIÓN COMPLETADA - TODOS LOS CAMBIOS SON CORRECTOS
```

### ✅ Si ve eso = ¡Todo perfecto!

---

## Resumen Visual

```
┌─────────────────────────────────────────────────────────────┐
│                     ANTES DE CORRECCIÓN                     │
├─────────────────────────────────────────────────────────────┤
│ • PROD-008: Sistema 3,940 vs Real 2,430 ❌                  │
│ • PROD-027: Stock 0 pero hay requisición ❌                  │
│ • PROD-068: Stock 2 pero real 0 ❌                          │
│ • 4 productos PENDIENTE sin marcar ❌                       │
│ • 58 discrepancias totales ❌                               │
└─────────────────────────────────────────────────────────────┘
                            ⬇️
                    Ejecutar script
                            ⬇️
┌─────────────────────────────────────────────────────────────┐
│                    DESPUÉS DE CORRECCIÓN                    │
├─────────────────────────────────────────────────────────────┤
│ • PROD-008: Sistema 2,430 = Real 2,430 ✅                   │
│ • PROD-027: Stock investigado ✅                            │
│ • PROD-068: Stock investigado ✅                            │
│ • 4 productos marcados como PENDIENTE ✅                    │
│ • 0 discrepancias ✅                                        │
│ • Sistema sincronizado con realidad ✅                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Archivos Importantes

| Archivo | Cuándo usar |
|---------|-----------|
| `correccion_completa.py` | **PASO 2** - Actualizar stocks |
| `verificar_correccion_completa.py` | **PASO 5** - Validar cambios |
| `RESUMEN_EJECUTIVO_DISCREPANCIAS.md` | Consulta rápida |
| `INFORME_COMPLETO_DISCREPANCIAS.md` | Análisis detallado |
| `leer_excel_discrepancias.py` | Ver datos del Excel |

---

## Preguntas Frecuentes

### P: ¿Es seguro ejecutar `correccion_completa.py`?
**R:** Sí. Se recomienda hacer un backup primero, pero el script:
- Solo actualiza stock_actual a valores REALES
- Respeta productos PENDIENTE (no los modifica)
- Crea auditoría de todos los cambios
- Es reversible si necesita deshacer

### P: ¿Qué pasa si las requisiciones bloqueadas son correctas?
**R:** Entonces Belem, Armando y Rosa pidieron productos que no existen.
- Puede ser error de ellos (pidieron algo no disponible)
- Puede ser error nuestro (se entregó sin registrar)
- Necesita investigación manual

### P: ¿Cuánto tiempo toma todo?
**R:** 25-40 minutos:
- 2-3 min: Corrección automática
- 15-30 min: Investigación manual
- 5 min: Marcar PENDIENTES
- 1 min: Verificación

### P: ¿Puedo ejecutar los scripts en otro orden?
**R:** No. SIEMPRE en este orden:
1. `correccion_completa.py` (PRIMERO)
2. Investigación manual (SEGUNDO)
3. Marcar PENDIENTES (TERCERO)
4. `verificar_correccion_completa.py` (ÚLTIMO)

---

## Ayuda Si Hay Problemas

### Si aparece error "Archivo no encontrado":
```powershell
# Verificar que está en la carpeta correcta
dir "Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"

# Debería mostrar el archivo
```

### Si aparece error de "usuario admin no encontrado":
```powershell
# Contactar soporte - significa que no hay usuario admin en BD
```

### Si el script se "congela":
```
Esperar 5 minutos. Si sigue igual:
- Presionar Ctrl+C
- Revisar conexión de BD
- Intentar nuevamente
```

---

## Siguiente Después de Completar

Una vez que todo esté correcto:

1. ✅ Requisiciones desbloqueadas podrán completarse
2. ✅ Stock será confiable para futuras requisiciones
3. ✅ Reportes mostrarán cifras exactas
4. ✅ Consumo de inventario será traceable

---

**¿Listo para comenzar?**

```bash
python correccion_completa.py
```

Espere a que termine y envíe el output a soporte para validación.
